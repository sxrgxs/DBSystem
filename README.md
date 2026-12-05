# DBSystem
DS115 - Data Structures/Algorithms in Data Science Project description MiniDB – A Scalable Data Management System

pip freeze > requirements.txt — requirements.txt with all dependencies for .venv
python -m venv .venv — .venv isolated python env creation
.venv\Scripts\activate — activation
pip install — yeah
all dependencies are in requirements.txt check it out. 
for download use python -m pip install -r requirements.txt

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