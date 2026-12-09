# DBSystem

https://github.com/sxrgxs/DBSystem

## Requirements

- Python 3
- Git
- pip

## How to install

**Clone**

```bash
git clone https://github.com/sxrgxs/DBSystem.git
```

**Create a venv**

```bash
python -m venv .venv
```

**Activate the virtual environment from the projects root**

```cmd
.venv\Scripts\activate.bat
```

**Install dependencies from `requirements.txt`**

```bash
python -m pip install -r requirements.txt
```

## How to run

First of all from `../data/generator.py` generate the data, `rows` controls the number of records

Afterward from the projects root:

```bash
python -m ui.app
```

It takes around 60s on my machine to load, it needs to initialize internal structures needed for the queries.

Once the server is running, open:

```text
http://127.0.0.1:5000
```

**Important!! The results of your queries are seen in the end of the page, please scroll down.**

To stop the server, press `Ctrl + C` in the terminal.

## Project Structure

```text
DBSystem/
│
├── core/
│   ├── __init__.py
│   ├── graph.py
│   ├── indexing.py
│   ├── query_engine.py
│   └── storage.py
│
├── data/
│   ├── dataset.json
│   └── generator.py
│
├── tests/
│   └── test.py
│
├── ui/
│   ├── templates/
│   │   └── index.html
│   └── app.py
├── LICENSE
├── README.md
├── requirements.txt
└── Technical_Report.pdf
```

### Main Directories

- **`core/`** AVL tree implementation, graph implementation, database storage, and query operations.
- **`data/`** JSON dataset and dataset generator.
- **`tests/`** Basic unit tests.
- **`ui/`** Application on flask.
- **`requirements.txt`** Dependencies.

## Technical Report

Check out technical report for more information!