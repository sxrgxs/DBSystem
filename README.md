# DBSystem
DS115 - Data Structures/Algorithms in Data Science Project description MiniDB – A Scalable Data Management System

pip freeze > requirements.txt — requirements.txt with all dependencies for .venv
python -m venv .venv — .venv isolated python env creation
.venv\Scripts\activate — activation
pip install — yeah
all dependencies are in requirements.txt check it out. 
for download use python -m pip install -r requirements.txt

# Class Hierarchy

```text
                           ABC
             ┌──────────────┴──────────────┐
             │                             │
           Tree                           Map
       ┌─────┴──────┐               ┌──────┴──────┐
       │            │               │             │
  BinaryTree   AbstractTree    AbstractMap    SortedMap
       │            │               │             │
       └─────┬──────┘               └──────┬──────┘
             │                             │
    AbstractBinaryTree             AbstractSortedMap
             │                             │
     LinkedBinaryTree                      │
             │                             │
             └──────────────┬──────────────┘
                            │
                         TreeMap
                            │
                       AVLTreeMap  ★
```

# Project Structure

```text
core/DSStruct/
├── trees.py
│   ├── Tree
│   ├── BinaryTree
│   ├── AbstractTree
│   ├── AbstractBinaryTree
│   └── LinkedBinaryTree
├── maps.py
│   ├── Map
│   ├── SortedMap
│   ├── AbstractMap
│   ├── AbstractSortedMap
│   └── TreeMap
└── AVLTreeMap.py
    └── AVLTreeMap  ★
```

  

[
    {
        "paper_id": "0b753d64-887d-4073-aa68-4fa0655f1da9",
        "title": "Manifold Isomorphism Bijectivity Manifold Isomorphism.",
        "author": "Elizabeth Garcia",
        "year": 1908,
        "field": "Mathematical Analysis.",
        "citation_count": 0,
        "references": []
    }
]

default put() with csv
62.60 s

pandas with csv
62.60 s

Bulk loading with csv
45.35 s

pandas with json
46.68 s

default put() with json
39.28 s

Bulk loading with json
11.18 s


 streamlit run D:\DBSystem\ui\app.py


I tested the same in-memory database with Streamlit and Flask. I kept the dataset and the AVL-based data structures unchanged. Only the interface was different.

## 1. Streamlit

### Initial startup

| Measurement | Time |
|---|---:|
| Import `core.storage` and build the data structures | 67.810618 s |
| UI setup | 0.126855 s |
| Total startup script | 67.938145 s |

Most of the startup time was spent loading the dataset and building the data structures. This happens when `core.storage` is imported for the first time. Later imports reuse the already loaded module, so the structures are not rebuilt on every search.

### Search after startup

| Measurement | Time |
|---|---:|
| `AVLTreeMap.get()` | 0.00004620 s (0.0462 ms) |
| Module import | 0.000001 s |
| UI setup | 0.000496 s |
| Total Python script | 0.001389 s (1.389 ms) |
| Time I waited for the result to appear | About 2 s |

I also tested a simple Streamlit page with static text. Its Python execution took only 0.00018810 s. This showed that the Python timing did not include all the time I experienced while waiting for the page to update.

## 2. Flask

I connected Flask to the same `indexed_data` structure. I only changed the interface, using Flask, HTML, and JavaScript.

| Measurement | Time |
|---|---:|
| Backend processing: JSON parsing, UUID conversion, and AVL lookup | 0.00062530 s (0.6253 ms) |
| Browser request and page update | 5.900 ms |

The result appeared much faster with Flask, and I did not notice the same delay as with Streamlit.

## 3. Conclusion

| Measurement | Streamlit | Flask |
|---|---:|---:|
| AVL lookup / backend processing | 0.0462 ms | 0.6253 ms |
| Measured Python execution / browser request | 1.389 ms | 5.900 ms |
| Time I waited for the result | About 2 s | Almost instant |

The timings in the first two rows are not exactly equivalent. For Streamlit, I measured the AVL lookup separately. For Flask, backend processing also includes parsing the JSON request and converting the UUID.

The main thing I learned is that a fast database lookup does not always mean that the user will see the result quickly. The interface and the communication between the browser and the backend also affect the response time.

For this project, I decided to use Flask with HTML, while keeping the existing in-memory database and data structures.


`python -m ui.app`