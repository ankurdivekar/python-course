"""Self-checking helpers for the exercises in the Python course notebooks.

Typical use, at the top of a notebook::

    import sys
    sys.path.insert(0, "../src")
    from course_tools import check, check_output

Then, after an exercise::

    check(total, 42, hint="Did you add all three numbers?")
    check_output("Hello, Ada!", inputs=["Ada"])

Later levels also use ``check_call``, ``check_raises``, ``check_tests``,
``check_module`` and ``check_script``. ``check`` and ``check_call`` also
understand NumPy and pandas values, and ``check_plot`` inspects a Matplotlib plot.

Nothing here is meant to be clever: each helper prints a short, friendly
verdict and never raises, so a wrong answer never stops "Run All".
"""

import builtins
import contextlib
import datetime
import io
import linecache
import math
import os
import random
import re
import subprocess
import sys
import types
from pathlib import Path

__all__ = ["check", "check_output", "check_call", "check_raises", "check_tests", "check_module", "check_script",
           "check_plot"]

_PASS = "✅ Correct!"


def _show(value):
    """repr() for display, shortened if it is very long."""
    text = repr(value)
    return text if len(text) <= 300 else text[:300] + "..."


def _fail(lines, hint, label=None):
    print(f"❌ {label}: not quite." if label else "❌ Not quite.")
    for line in lines:
        print("   " + line.replace("\n", "\n   "))
    if hint:
        print("💡 Hint:", hint)


def _caller_label(depth=2):
    """The text of the first argument in the line that called check(), e.g. 'total'."""
    try:
        frame = sys._getframe(depth)
        line = linecache.getline(frame.f_code.co_filename, frame.f_lineno)
        match = re.search(r"\bcheck\(\s*([A-Za-z_][\w.\[\]]*)\s*,", line)
        return match.group(1) if match else None
    except Exception:  # noqa: BLE001 - a missing label is never worth an error
        return None


# NumPy and pandas are only installed from Level 5, so they are never imported here.
# If a value comes from one of them, it is already in sys.modules.

_FAMILIES = {"b": "boolean", "i": "integer", "u": "integer", "f": "float", "c": "complex",
             "U": "text", "M": "datetime", "m": "timedelta", "O": "object"}


def _plain(value):
    """Turn a NumPy scalar into the matching built-in value, e.g. np.int64(5) into 5."""
    np = sys.modules.get("numpy")
    if np is not None and isinstance(value, np.generic) and value.dtype.kind in "biufcU":
        return value.item()
    return value


def _tolerance(actual, expected, tol):
    """Allow more rounding noise for low-precision floats such as float32."""
    np = sys.modules.get("numpy")
    if np is not None:
        for value in (actual, expected):
            dtype = getattr(value, "dtype", None)
            if isinstance(dtype, np.dtype) and dtype.kind == "f" and dtype.itemsize < 8:
                tol = max(tol, 8 * float(np.finfo(dtype).eps))
    return tol


def _family(dtype):
    """The kind of data a dtype holds. int32 and int64 are the same answer; int and float are not."""
    pd = sys.modules.get("pandas")
    if pd is not None:
        if isinstance(dtype, pd.CategoricalDtype):
            return "category"
        if isinstance(dtype, pd.StringDtype):
            return "text"
        if isinstance(dtype, pd.DatetimeTZDtype):
            return f"datetime ({dtype.tz})"
    return _FAMILIES.get(dtype.kind, str(dtype))


def _holds_data(value):
    """True for NumPy/pandas collections, or a list, tuple or dict containing one."""
    np, pd = sys.modules.get("numpy"), sys.modules.get("pandas")
    if np is not None and isinstance(value, np.ndarray):
        return True
    if pd is not None and isinstance(value, (pd.DataFrame, pd.Series, pd.Index, pd.api.extensions.ExtensionArray)):
        return True
    if isinstance(value, dict):
        value = list(value.values())
    return isinstance(value, (list, tuple)) and any(_holds_data(item) for item in value)


def _wrong_type(actual, wanted):
    return [f"Expected a value of type {wanted}.", f"Your answer has type {type(actual).__name__}: {_show(actual)}"]


def _wrong_value(actual, expected):
    return [f"Expected: {_show(expected)}", f"You got:  {_show(actual)}"]


def _mismatches(actual, expected, tol):
    """A boolean array marking where two arrays of the same shape differ."""
    np = sys.modules["numpy"]
    kinds = {actual.dtype.kind, expected.dtype.kind}
    if kinds <= set("fc"):
        return ~np.isclose(actual, expected, rtol=tol, atol=tol, equal_nan=True)
    if kinds <= set("mM"):
        return ~((actual == expected) | (np.isnat(actual) & np.isnat(expected)))
    if "O" in kinds:
        bad = np.zeros(expected.shape, dtype=bool)
        for index in np.ndindex(expected.shape):
            bad[index] = _difference(actual[index], expected[index], tol) is not None
        return bad
    return np.asarray(actual != expected)


def _array_difference(actual, expected, tol):
    np = sys.modules["numpy"]
    if not isinstance(actual, np.ndarray):
        return _wrong_type(actual, "ndarray (a NumPy array)")
    if actual.shape != expected.shape:
        return [f"Expected an array of shape {expected.shape}, but yours has shape {actual.shape}."]

    def family(array):
        if array.dtype.kind == "O" and all(isinstance(item, str) for item in array.flat):
            return "text"
        return _family(array.dtype)

    if family(actual) != family(expected):
        return [f"Expected {family(expected)} data (dtype {expected.dtype}), but yours has dtype {actual.dtype}."]
    bad = _mismatches(actual, expected, tol)
    if not bad.any():
        return None
    first = tuple(int(i) for i in np.argwhere(bad)[0])
    where = first[0] if len(first) == 1 else first
    return [
        f"{int(bad.sum())} of {expected.size} values differ. The first is at index {where}:",
        f"Expected: {_show(_plain(expected[first]))}",
        f"You got:  {_show(_plain(actual[first]))}",
    ]


def _labels_difference(actual, expected, what):
    if actual.equals(expected):
        return None
    wanted, got = list(expected), list(actual)
    reordered = sorted(map(repr, wanted)) == sorted(map(repr, got))
    first = f"The {what} are right, but in a different order." if reordered else f"The {what} do not match."
    return [first, *_wrong_value(got, wanted)]


def _column_difference(actual, expected, tol):
    """Compare the dtype and values of two Series of the same length (labels are checked elsewhere)."""
    np, pd = sys.modules["numpy"], sys.modules["pandas"]
    if _family(actual.dtype) != _family(expected.dtype):
        return [f"Expected {_family(expected.dtype)} data (dtype {expected.dtype}), but yours has dtype {actual.dtype}."]
    if isinstance(expected.dtype, pd.CategoricalDtype) and expected.dtype.ordered:
        order = list(expected.dtype.categories)
        if not actual.dtype.ordered or list(actual.dtype.categories) != order:
            return [f"Expected an ordered category with the order {_show(order)}."]
    missing_actual, missing_expected = actual.isna().to_numpy(), expected.isna().to_numpy()
    bad = missing_actual != missing_expected
    present = ~(missing_actual | missing_expected)
    options = {"dtype": float} if expected.dtype.kind == "f" else {}
    bad[present] = _mismatches(actual[present].to_numpy(**options), expected[present].to_numpy(**options), tol)
    if not bad.any():
        return None
    first = int(np.flatnonzero(bad)[0])
    return [
        f"{int(bad.sum())} of {len(expected)} values differ. The first is in the row labelled {_show(_plain(expected.index[first]))}:",
        f"Expected: {_show(_plain(expected.iloc[first]))}",
        f"You got:  {_show(_plain(actual.iloc[first]))}",
    ]


def _series_difference(actual, expected, tol):
    pd = sys.modules["pandas"]
    if not isinstance(actual, pd.Series):
        return _wrong_type(actual, "Series (a pandas Series)")
    if len(actual) != len(expected):
        return [f"Expected {len(expected)} rows, but yours has {len(actual)}."]
    return (_labels_difference(actual.index, expected.index, "row labels (the index)")
            or _column_difference(actual, expected, tol))


def _frame_difference(actual, expected, tol):
    pd = sys.modules["pandas"]
    if not isinstance(actual, pd.DataFrame):
        return _wrong_type(actual, "DataFrame (a pandas DataFrame)")
    if actual.shape != expected.shape:
        return [f"Expected {expected.shape[0]} rows and {expected.shape[1]} columns, "
                f"but yours has {actual.shape[0]} rows and {actual.shape[1]} columns."]
    problem = (_labels_difference(actual.columns, expected.columns, "column names")
               or _labels_difference(actual.index, expected.index, "row labels (the index)"))
    if problem:
        return problem
    for position, name in enumerate(expected.columns):
        problem = _column_difference(actual.iloc[:, position], expected.iloc[:, position], tol)
        if problem:
            return [f"In column {name!r}:", *problem]
    return None


def _difference(actual, expected, tol=1e-9):
    """None if ``actual`` is a right answer, otherwise lines explaining what is wrong."""
    np, pd = sys.modules.get("numpy"), sys.modules.get("pandas")
    tol = _tolerance(actual, expected, tol)
    actual, expected = _plain(actual), _plain(expected)

    if pd is not None:
        if isinstance(expected, pd.DataFrame):
            return _frame_difference(actual, expected, tol)
        if isinstance(expected, pd.Series):
            return _series_difference(actual, expected, tol)
        for kind in (pd.Index, pd.api.extensions.ExtensionArray):
            if isinstance(expected, kind):
                if not isinstance(actual, kind):
                    return _wrong_type(actual, type(expected).__name__)
                if len(actual) != len(expected):
                    return [f"Expected {len(expected)} values, but yours has {len(actual)}."]
                return _column_difference(pd.Series(actual), pd.Series(expected), tol)
    if np is not None and isinstance(expected, np.ndarray):
        return _array_difference(actual, expected, tol)

    # Exact types matter: 5 vs 5.0, 5 vs "5" and True vs 1 are all different answers.
    if type(actual) is not type(expected):
        return _wrong_type(actual, type(expected).__name__)

    if isinstance(expected, float):
        both_nan = math.isnan(actual) and math.isnan(expected)
        ok = both_nan or math.isclose(actual, expected, rel_tol=tol, abs_tol=tol)
    elif pd is not None and expected is pd.NA:
        ok = True
    elif isinstance(expected, (list, tuple, dict)) and (_holds_data(expected) or _holds_data(actual)):
        # == does not work on containers of arrays, so compare item by item.
        if isinstance(expected, dict):
            if actual.keys() != expected.keys():
                return _wrong_value(list(actual), list(expected))
            keys = list(expected)
        else:
            if len(actual) != len(expected):
                return [f"Expected {len(expected)} items, but yours has {len(actual)}."]
            keys = range(len(expected))
        for key in keys:
            problem = _difference(actual[key], expected[key], tol)
            if problem:
                return [f"In item {key!r}:", *problem]
        return None
    else:
        ok = actual == expected

    return None if ok else _wrong_value(actual, expected)


def _safe_difference(actual, expected, tol=1e-9):
    """Like _difference, but never raises."""
    try:
        return _difference(actual, expected, tol)
    except Exception as error:  # noqa: BLE001
        return [f"I could not compare your answer with the expected one ({type(error).__name__}: {error}).",
                f"Your answer has type {type(actual).__name__}."]


def check(actual, expected, hint=None, tol=1e-9):
    """Compare ``actual`` (your answer) with ``expected`` and say how it went.

    Types matter: ``5`` and ``5.0`` are different answers, and so are ``5`` and
    ``"5"``. Floats are compared with a tolerance of ``tol`` so that tiny
    rounding noise (see the Numbers notebook) does not count as a mistake.

    NumPy scalars count as the matching Python number. Arrays must match in
    shape, kind of data and values. Series and DataFrames must also have the
    same row labels and column names, in the same order (the *names* of a
    Series or an index are ignored).
    """
    label = _caller_label()
    if actual is None and expected is not None:
        _fail(["Your answer is still None. Replace the placeholder with your solution."], hint, label)
        return

    problem = _safe_difference(actual, expected, tol)
    if problem is None:
        print(f"✅ {label} is correct!" if label else _PASS)
    else:
        _fail(problem, hint, label)


def _last_cell_source():
    """Source of the most recent cell that ran before the current one and is not a check cell."""
    try:
        ip = get_ipython()  # noqa: F821  (defined inside Jupyter/IPython)
    except NameError:
        return None, None
    history = ip.user_ns.get("In", [])
    for source in reversed(history[:-1]):
        stripped = source.strip()
        if stripped and not stripped.startswith("check"):
            return ip, source
    return ip, None


def _normalise(text):
    lines = [line.rstrip() for line in text.rstrip().split("\n")]
    return "\n".join(lines)


def check_output(expected, inputs=None, hint=None, seed=None):
    """Re-run your most recent code cell and compare what it prints with ``expected``.

    - ``inputs``: answers handed to ``input()``, in order, so you do not have to type them.
      (The prompt text itself is not part of the captured output.)
    - ``seed``: seeds the ``random`` module first, so programs that use random numbers
      behave predictably.

    Trailing spaces and trailing blank lines are ignored; everything else must match.
    """
    ip, source = _last_cell_source()
    if ip is None:
        print("⚠️  check_output only works inside a Jupyter notebook.")
        return
    if source is None:
        print("⚠️  Run the cell with your code first, then run this check cell.")
        return

    queue = list(inputs or [])

    def fake_input(prompt=""):
        if not queue:
            raise EOFError("your program asked for more input than the check supplied")
        return queue.pop(0)

    buffer = io.StringIO()
    real_input = builtins.input
    problem = None
    builtins.input = fake_input
    try:
        if seed is not None:
            random.seed(seed)
        code = compile(ip.transform_cell(source), "<your cell>", "exec")
        with contextlib.redirect_stdout(buffer):
            exec(code, ip.user_ns)
    except BaseException as error:  # noqa: BLE001 - we want to report anything the student's code raised
        problem = f"{type(error).__name__}: {error}"
    finally:
        builtins.input = real_input

    first_line = source.strip().split("\n")[0]
    got = _normalise(buffer.getvalue())
    want = _normalise(expected)

    if problem is None and got == want:
        print(_PASS)
        return

    print("❌ Not quite.")
    print(f"   (I ran your most recent code cell, the one starting with: {first_line[:60]!r})")
    if inputs:
        print(f"   Inputs supplied: {list(inputs)}")
    if problem:
        print(f"   Your code stopped with an error: {problem}")
    print("   Expected output:")
    print(_indent(want))
    print("   Your output:")
    print(_indent(got))
    if problem is None:
        expected_lines, got_lines = want.split("\n"), got.split("\n")
        for number, (a, b) in enumerate(zip(expected_lines, got_lines), start=1):
            if a != b:
                print(f"   First difference is on output line {number}.")
                break
        else:
            print("   The outputs differ in length: one has extra or missing lines.")
    if hint:
        print("💡 Hint:", hint)


def _indent(text):
    if not text:
        return "      (nothing was printed)"
    return "\n".join("      |" + line for line in text.split("\n"))


def _report_call(call, expected, hint):
    """Run call() and report whether it returned expected, without ever raising."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            actual = call()
    except Exception as error:  # noqa: BLE001
        _fail([f"Your code stopped with an error: {type(error).__name__}: {error}"], hint)
        return
    problem = _safe_difference(actual, expected)
    if problem is None:
        print(_PASS)
    else:
        _fail(problem, hint)


def check_call(func, args, expected, hint=None):
    """Call ``func(*args)`` and compare the result with ``expected``.

    Like ``check``, but an error inside your function is reported instead of
    stopping the notebook.
    """
    _report_call(lambda: func(*args), expected, hint)


def check_raises(error_type, func, *args, hint=None):
    """Check that ``func(*args)`` raises an exception of type ``error_type``."""
    wanted = error_type.__name__
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            result = func(*args)
    except error_type:
        print(_PASS)
        return
    except Exception as error:  # noqa: BLE001
        _fail([f"Expected a {wanted}, but got {type(error).__name__}: {error}"], hint)
        return
    _fail([f"Expected a {wanted}, but the function returned {_show(result)}."], hint)


def check_tests(test, name, good, broken, hint=None):
    """Check a test function you wrote.

    A useful test passes for a correct version of the function called ``name``
    (``good``) and fails for each faulty version in ``broken``.
    """
    namespace = test.__globals__
    missing = object()
    original = namespace.get(name, missing)

    def run_with(version):
        namespace[name] = version
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                test()
        except Exception as error:  # noqa: BLE001
            return error
        return None

    try:
        error = run_with(good)
        if error is not None:
            _fail([f"Your test fails on a correct {name}(): {type(error).__name__}: {error}"], hint)
            return
        missed = sum(run_with(version) is None for version in broken)
    finally:
        if original is missing:
            namespace.pop(name, None)
        else:
            namespace[name] = original

    if missed:
        _fail([f"Your test passed on {missed} of {len(broken)} faulty versions of {name}(). Add cases that catch them."], hint)
    else:
        print(f"✅ Your test caught all {len(broken)} faulty versions!")


def _load_module(path):
    """Import a .py file afresh, so that your latest saved version is the one tested."""
    path = Path(path)
    module = types.ModuleType(path.stem)
    module.__file__ = str(path)
    folder = str(path.parent.resolve())
    before = set(sys.modules)
    sys.path.insert(0, folder)
    try:
        # Forget neighbouring modules imported earlier, so edits to them are seen too.
        for neighbour in path.parent.glob("*.py"):
            sys.modules.pop(neighbour.stem, None)
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), module.__dict__)
    finally:
        sys.path.remove(folder)
        for name in set(sys.modules) - before:
            if str(getattr(sys.modules[name], "__file__", "")).startswith(folder):
                del sys.modules[name]
    return module


def check_module(path, func_name, args, expected, hint=None):
    """Load the file at ``path``, call its function ``func_name`` and compare the result."""
    _report_call(lambda: getattr(_load_module(path), func_name)(*args), expected, hint)


def check_script(path, expected, args=(), hint=None):
    """Run ``python path *args`` as in a terminal and compare what it prints."""
    try:
        done = subprocess.run(
            [sys.executable, str(path), *args],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"},
        )
    except subprocess.TimeoutExpired:
        _fail(["Your script took too long (is it waiting for input, or looping forever?)."], hint)
        return
    got, want = _normalise(done.stdout), _normalise(expected)
    if done.returncode == 0 and got == want:
        print(_PASS)
        return
    lines = [f"Command: python {path} {' '.join(args)}".rstrip()]
    if done.returncode != 0:
        last = done.stderr.strip().split("\n")[-1]
        lines.append(f"The script stopped with an error: {last}")
    lines += ["Expected output:", _indent(want), "Your output:", _indent(got)]
    _fail(lines, hint)


def _is_dates(values):
    return values.dtype.kind == "M" or (
        values.dtype.kind == "O" and values.size > 0 and isinstance(values.flat[0], datetime.date))


def _tick_names(axis, positions):
    """The tick label at each position, for bar and scatter plots with categories on an axis."""
    ticks = {round(float(location), 6): label.get_text()
             for location, label in zip(axis.get_ticklocs(), axis.get_ticklabels())}
    # Bars in a group sit either side of their tick, so round to the whole number.
    return [ticks.get(round(float(position)), "") for position in positions]


def _same_data(drawn, wanted, axis):
    """True if the data on the plot matches the expected values (numbers, dates or category names)."""
    np = sys.modules["numpy"]
    drawn, wanted = np.asarray(drawn), np.asarray(wanted)
    if drawn.shape != wanted.shape:
        return False
    if _is_dates(wanted) or _is_dates(drawn):
        dates = sys.modules["matplotlib.dates"]
        drawn = np.asarray(dates.date2num(drawn)) if _is_dates(drawn) else drawn
        wanted = np.asarray(dates.date2num(wanted)) if _is_dates(wanted) else wanted
    if drawn.dtype.kind in "biuf" and wanted.dtype.kind in "biuf":
        return bool(np.isclose(drawn.astype(float), wanted.astype(float), rtol=1e-6, atol=1e-9, equal_nan=True).all())
    if drawn.dtype.kind in "biuf":
        return _tick_names(axis, drawn) == [str(value) for value in wanted]
    return list(drawn) == list(wanted)


def _drawn_series(ax):
    """What is on the Axes, as (x, y, axis holding x, axis holding y) for each kind of plot."""
    plots = {"line": [], "scatter": [], "bar": []}
    for line in ax.lines:
        # plot(x, y, "o") draws markers only, which is a scatter plot to the eye.
        kind = "scatter" if line.get_linestyle() in ("None", "", " ") else "line"
        plots[kind].append((line.get_xdata(), line.get_ydata(), ax.xaxis, ax.yaxis))
    for collection in ax.collections:
        if type(collection).__name__ == "PathCollection":
            offsets = collection.get_offsets()
            plots["scatter"].append((offsets[:, 0], offsets[:, 1], ax.xaxis, ax.yaxis))
    for container in ax.containers:
        if type(container).__name__ != "BarContainer":
            continue
        if container.orientation == "horizontal":
            centres = [bar.get_y() + bar.get_height() / 2 for bar in container]
            plots["bar"].append((centres, [bar.get_width() for bar in container], ax.yaxis, ax.xaxis))
        else:
            centres = [bar.get_x() + bar.get_width() / 2 for bar in container]
            plots["bar"].append((centres, [bar.get_height() for bar in container], ax.xaxis, ax.yaxis))
    return plots


def _normalise_label(text):
    return " ".join(str(text).split()).casefold()


def _plot_problems(ax, series, texts, legend):
    axes = sys.modules.get("matplotlib.axes")
    if ax is None:
        return ["Your plot is still None. Replace the placeholder with your solution."]
    if axes is None or not isinstance(ax, axes.Axes):
        return ["Expected a Matplotlib Axes (the `ax` in `fig, ax = plt.subplots()`).",
                f"Your answer has type {type(ax).__name__}."]

    problems = []
    drawn = _drawn_series(ax)
    for kind, wanted in series.items():
        if wanted is None:
            continue
        found = drawn[kind]
        if not found:
            problems.append(f"I could not find a {kind} plot on these axes.")
            continue
        if wanted is True:
            continue
        for number, (x, y) in enumerate(wanted, start=1):
            which = f"{kind} series {number}" if len(wanted) > 1 else f"the {kind} plot"
            same_y = [item for item in found if _same_data(item[1], y, item[3])]
            if not same_y:
                problems.append(f"The values (heights or y data) of {which} are not what I expected.")
            elif x is not None and not any(_same_data(item[0], x, item[2]) for item in same_y):
                problems.append(f"The values of {which} are right, but their positions (x data or categories) are not.")

    found_texts = {
        "title": [ax.get_title(loc=place) for place in ("center", "left", "right")],
        "x-axis label": [ax.get_xlabel()],
        "y-axis label": [ax.get_ylabel()],
    }
    for name, wanted in texts.items():
        if wanted is None:
            continue
        got = next((text for text in found_texts[name] if text.strip()), "")
        if not got:
            problems.append(f"The plot needs a {name}.")
        elif wanted is not True and _normalise_label(got) != _normalise_label(wanted):
            problems.append(f"Expected the {name} {wanted!r}, but it is {got!r}.")

    if legend is not None:
        box = ax.get_legend()
        got = [text.get_text() for text in box.get_texts()] if box else []
        if not got:
            problems.append("The plot needs a legend (give each series a label=, then call ax.legend()).")
        elif legend is not True and sorted(map(_normalise_label, got)) != sorted(map(_normalise_label, legend)):
            problems.append(f"Expected the legend entries {list(legend)}, but they are {got}.")
    return problems


def check_plot(ax, lines=None, scatter=None, bars=None, title=None, xlabel=None, ylabel=None,
               legend=None, hint=None):
    """Check a Matplotlib plot by looking at what is on the Axes ``ax``.

    Only what you pass is checked.

    - ``lines``, ``scatter``, ``bars``: a list of ``(x, y)`` pairs that must be
      on the plot, in any order. Use ``(None, y)`` to ignore x. For bars, x is
      the category names (or positions) and y the bar lengths; histograms are
      bar plots too. Pass ``True`` to accept any data of that kind.
      Use ``(None, y)`` for line plots made with pandas ``.plot()`` from a text
      or date index, which do not keep the original x values.
    - ``title``, ``xlabel``, ``ylabel``: the expected text (capitals and extra
      spaces are ignored), or ``True`` to accept any text.
    - ``legend``: the expected entries, or ``True`` for any legend.

    Colours, styles and whether the chart is easy to read are not checked.
    """
    try:
        problems = _plot_problems(
            ax,
            {"line": lines, "scatter": scatter, "bar": bars},
            {"title": title, "x-axis label": xlabel, "y-axis label": ylabel},
            legend,
        )
    except Exception as error:  # noqa: BLE001
        problems = [f"I could not check this plot ({type(error).__name__}: {error})."]
    if problems:
        _fail(problems, hint)
    else:
        print(_PASS)
