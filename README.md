# Python

Course notebooks for **Python**, a multi-level course that takes you from first principles to professional proficiency. Work through the levels as you need them: stop after any level, skip the ones you already know, or come back later. Each level assumes the ones before it, and Level 1 assumes no programming experience at all.

You work in [Jupyter](https://jupyter.org/) notebooks: each one teaches one idea with small runnable examples, then gives you exercises that check your answers as you go.

## Getting started

You need [uv](https://docs.astral.sh/uv/), a fast Python tool that also installs the right version of Python (3.12) for you. Install it from the terminal:

```bash
# macOS or Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Clone the repository and start Jupyter:

```bash
git clone https://github.com/ankurdivekar/python-course.git
cd python-course
uv sync
uv run jupyter lab
```

Then open the `notebooks` folder and start with `00_Welcome_and_Setup.ipynb`. It covers how notebooks work and has a troubleshooting checklist.

For Levels 1 and 2 that is all you need. From Level 3 on, notebooks need extra packages, and each of those notebooks tells you the exact command. In general, to work at **Level N** (which includes everything from the levels before it):

```bash
uv sync --group levelN
uv run --group levelN jupyter lab
```

## How the course is organised

| Level | Theme | After finishing you can... |
|---|---|---|
| 1. Foundations | Setup, data types, input, decisions, loops | write interactive programs with variables, text, numbers, decisions and loops |
| 2. Data Structures and Functions | Lists, tuples, dicts, sets, functions | organise data and structure code into reusable functions |
| 3. Practical Python | Debugging, exceptions, testing, files, modules, data formats, scripts | write programs that handle errors, read and write files, and run as scripts |
| 4. Idiomatic Python and OOP | Comprehensions, functional tools, classes | write idiomatic Python and model problems with classes |
| 5. Python for Data | NumPy, Matplotlib, pandas | load, clean, analyse and visualise real datasets |
| 6. Advanced Language Features | Closures, decorators, iterators, context managers, typing | use Python's deeper features with confidence |
| 7. Software Design | Refactoring, SOLID, design patterns | design maintainable, extensible code |
| 8. Software Engineering Practice | Packaging, logging, CLIs, git, tooling, CI, docs | build, test and ship a professional-quality library |
| 9. Performance and Concurrency | Memory model, profiling, threads, processes, asyncio | find bottlenecks and choose the right concurrency model |
| 10. Python in the Real World | HTTP, databases, web APIs, automation | build and deploy real applications |

Notebook file names are numbered in the order you should work through them, continuing across levels. New material is added level by level.

## Notebook index

### Level 1 · Foundations

| # | Notebook | What you learn |
|---|---|---|
| 00 | [Welcome and Setup](notebooks/00_Welcome_and_Setup.ipynb) | What programming is, how notebooks work, setup and troubleshooting |
| 01 | [Your First Programs](notebooks/01_Your_First_Programs.ipynb) | `print()`, comments, reading error messages |
| 02 | [Variables and Assignment](notebooks/02_Variables_and_Assignment.ipynb) | Naming values, types, swapping |
| 03 | [Numbers and Math](notebooks/03_Numbers_and_Math.ipynb) | Integers, floats, operators, the `math` module |
| 04 | [Strings](notebooks/04_Strings.ipynb) | Creating, indexing and slicing text |
| 05 | [String Methods and Formatting](notebooks/05_String_Methods_and_Formatting.ipynb) | Cleaning text, f-strings, Unicode |
| 06 | [User Input and Type Conversion](notebooks/06_User_Input_and_Type_Conversion.ipynb) | `input()`, `int()`, `float()`, `bool()` |
| 07 | [Booleans and Comparisons](notebooks/07_Booleans_and_Comparisons.ipynb) | `True`/`False`, `and`/`or`/`not`, truthiness |
| 08 | [Conditionals](notebooks/08_Conditionals.ipynb) | `if`, `elif`, `else`, `match` |
| 09 | [While Loops](notebooks/09_While_Loops.ipynb) | Repeating until something changes |
| 10 | [For Loops and Range](notebooks/10_For_Loops_and_Range.ipynb) | `for`, `range()`, `enumerate()`, `zip()` |
| 11 | [Nested Loops and Loop Patterns](notebooks/11_Nested_Loops_and_Loop_Patterns.ipynb) | Grids, common patterns, and the **Level 1 project**: a number-guessing game |

### Level 2 · Data Structures and Functions

| # | Notebook | What you learn |
|---|---|---|
| 12 | [Lists](notebooks/12_Lists.ipynb) | Ordered, changeable sequences; aliasing vs. copying; nested lists |
| 13 | [Tuples and Unpacking](notebooks/13_Tuples_and_Unpacking.ipynb) | Fixed-size groupings, packing and unpacking, `*` unpacking |
| 14 | [Dictionaries](notebooks/14_Dictionaries.ipynb) | Key-value lookup, counters, nested dicts |
| 15 | [Sets](notebooks/15_Sets.ipynb) | Unique collections and set operations |
| 16 | [Choosing the Right Collection](notebooks/16_Choosing_the_Right_Collection.ipynb) | Comparing list, tuple, dict, set and string; mixed structures |
| 17 | [Functions](notebooks/17_Functions.ipynb) | `def`, `return`, docstrings, reuse |
| 18 | [Function Arguments and Scope](notebooks/18_Function_Arguments_and_Scope.ipynb) | Keyword and default arguments, `*args`/`**kwargs`, scope, mutable defaults |
| 19 | [Recursion and Function Design](notebooks/19_Recursion_and_Function_Design.ipynb) | Recursion (optional), small single-purpose functions, decomposing programs |

### Level 3 · Practical Python

Needs `uv sync --group level3`.

| # | Notebook | What you learn |
|---|---|---|
| 20 | [Errors and Debugging](notebooks/20_Errors_and_Debugging.ipynb) | Kinds of errors, reading tracebacks, a debugging method, `assert` |
| 21 | [Exception Handling](notebooks/21_Exception_Handling.ipynb) | `try`, `except`, `else`, `finally`, `raise` |
| 22 | [Testing Your Code](notebooks/22_Testing_Your_Code.ipynb) | `assert`, `pytest`, edge cases, writing tests first |
| 23 | [Files and Paths](notebooks/23_Files_and_Paths.ipynb) | Reading and writing files, `pathlib`, missing files |
| 24 | [Modules and the Standard Library](notebooks/24_Modules_and_the_Standard_Library.ipynb) | `import`, your own modules, a tour of useful modules |
| 25 | [Working with Data Formats](notebooks/25_Working_with_Data_Formats.ipynb) | CSV, JSON, a first look at web APIs |
| 26 | [Environments and Scripts](notebooks/26_Environments_and_Scripts.ipynb) | Virtual environments, `uv`, scripts, `sys.argv`, multi-file programs |

### Level 4 · Idiomatic Python and OOP

Needs `uv sync --group level4`.

| # | Notebook | What you learn |
|---|---|---|
| 27 | [Comprehensions and Generators](notebooks/27_Comprehensions_and_Generators.ipynb) | List, dict and set comprehensions, generator expressions, `yield` |
| 28 | [Functional Tools and Sorting](notebooks/28_Functional_Tools_and_Sorting.ipynb) | Functions as values, `lambda`, `key=`, `map`/`filter`, `any`/`all` |
| 29 | [Classes and Objects](notebooks/29_Classes_and_Objects.ipynb) | `__init__`, `self`, methods, instance vs. class attributes |
| 30 | [Inheritance and Composition](notebooks/30_Inheritance_and_Composition.ipynb) | Subclasses, `super()`, polymorphism, custom exceptions, composition |
| 31 | [Special Methods and Dataclasses](notebooks/31_Special_Methods_and_Dataclasses.ipynb) | `__repr__`, `__eq__`, operators, `@dataclass`, `@property` |
| 32 | [Project: Text Adventure](notebooks/32_Project_Text_Adventure_or_Game.ipynb) | The **Level 4 project**: a game built from cooperating classes |

### Level 5 · Python for Data

Needs `uv sync --group level5`. Notebooks 35 to 42 download small datasets from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/datasets) the first time they run, so you need an internet connection once for each dataset.

| # | Notebook | What you learn |
|---|---|---|
| 33 | [NumPy](notebooks/33_NumPy.ipynb) | Arrays, vectorised maths, broadcasting, masks, simulation |
| 34 | [Matplotlib](notebooks/34_Matplotlib.ipynb) | Line, scatter, bar and histogram plots; labels, subplots, saving |
| 35 | [pandas: Series and DataFrames](notebooks/35_Pandas_Series_and_DataFrames.ipynb) | Tables with labelled columns, loading and saving, a first look at data |
| 36 | [pandas: Selecting and Filtering](notebooks/36_Pandas_Selecting_and_Filtering.ipynb) | `loc`, `iloc`, conditions, sorting, changing values safely |
| 37 | [pandas: Cleaning and Transforming](notebooks/37_Pandas_Cleaning_and_Transforming.ipynb) | Missing values, duplicates, types, text and dates |
| 38 | [pandas: GroupBy and Aggregation](notebooks/38_Pandas_GroupBy_and_Aggregation.ipynb) | Split, apply, combine; pivot tables |
| 39 | [pandas: Combining and Reshaping](notebooks/39_Pandas_Combining_and_Reshaping.ipynb) | `concat`, `merge`, wide and long data |
| 40 | [pandas: Time Series](notebooks/40_Pandas_Time_Series.ipynb) | Date indexes, resampling, rolling windows, gaps |
| 41 | [Exploring and Visualizing Data](notebooks/41_Exploring_and_Visualizing_Data.ipynb) | An exploration workflow, correlation, outliers, honest charts |
| 42 | [Project: Data Analysis](notebooks/42_Project_Data_Analysis.ipynb) | The **Level 5 project**: when is a motorway busy, and what affects it? |

Levels 6 to 10 are coming.

## How the notebooks work

Every notebook has the same shape: learning goals, why the idea matters, short explanations with runnable examples, a section on common mistakes, graded exercises (warm-up, practice, stretch) and a recap.

- **Run cells one at a time** with `Shift + Enter`. Some cells are marked *"⚠️ Expected to fail"*: they show an error on purpose so you learn to read it, and *Run All* will stop there.
- **Exercises check themselves.** Write your answer in the starter cell and run it, then run the check cell below it. `check(answer, expected)` compares a value; `check_output(expected_text)` re-runs your most recent code cell and compares what it prints (supplying `input()` answers for you where needed). Later notebooks add a few more, for checking errors, tests and scripts. In Level 5, `check` also compares arrays and tables, and `check_plot` looks at the data and labels on a chart (not its colours or readability). All live in [`src/course_tools.py`](src/course_tools.py).
- **Some notebooks create files.** They go in `notebooks/work/`, which you can delete at any time. Made-up sample data is in `notebooks/data/`; downloaded datasets are kept in `notebooks/work/datasets/`. If a dataset file goes missing or gets changed, delete that dataset's folder there and rerun the cell to download it again.
- **Try before you peek.** If a hint is offered, open it only after you've tried.

## License

Code is MIT-licensed and course text is CC BY-SA 4.0. See [LICENSE.md](LICENSE.md).

## Updates

This repository is updated automatically as new material is released. Run `git pull` regularly to get the latest notebooks.
