# Sort & Search Visualizer

**CISC-121 | Queen's University**

## 🎬 Demo Video

[Watch the Project Demonstration](https://1drv.ms/v/c/62161980904756a4/IQBz9ftjxnH4Rp5T_vDfYWhyASzCqUAL1F7n4EGbnRj-k3M?e%3D54kN7b)

## Project Description

Sort & Search Visualizer is a Python desktop application that shows how sorting and searching algorithms work, **one step at a time**.

Sorting algorithms are hard to understand from code alone. In this app, every comparison and swap is animated on a bar chart, explained in a short sentence, and matched to a highlighted line of pseudocode. Users can slow the algorithm down, pause it, go forward one step at a time, use their own numbers, and compare all the algorithms on the same list.

**Intended users:** students learning algorithms (like CISC-121 students) who want to *see* why Bubble Sort is slow, how Quick Sort uses a pivot, or how Binary Search cuts the list in half.

## Screenshots

*Figure 1: Main application interface (Bubble Sort running).*

![Main interface](screenshot.png)

## Features

- **7 algorithms**: Bubble Sort, Insertion Sort, Selection Sort, Merge Sort, Quick Sort, Linear Search, Binary Search.
- **Animated bar chart** with colours for comparing, swapping, pivot, sorted, and parts of the list ruled out by the search.
- **Step-by-step explanation** of every action (e.g. *"55 is bigger than 39, so swap them"*).
- **Live pseudocode** with the current line highlighted.
- **Live counters** for comparisons, swaps/writes and steps.
- **Controls:** Start/Pause, Step, Reset, New random array, speed slider, size slider (5–60 bars).
- **Custom input:** type your own list, e.g. `38, 7, 91, 15`. Wrong input shows an error message.
- **Test lists:** Sorted, Reversed and Nearly sorted buttons, to show best and worst cases.
- **Compare all sorts:** runs all 5 sorting algorithms on the same list and shows a table and a bar chart of their work.
- **Search target line:** a dashed line shows the value being searched for.
- **Big-O information** and a short description for each algorithm.
- **Keyboard shortcuts:** `Space` = start/pause, `→` = step, `R` = reset.

## Technologies Used

- Python 3
- Tkinter (built into Python) for the GUI
- Python standard library: `random`

## Installation and Running the Application

### Prerequisites

- Python 3.8 or newer ([python.org](https://www.python.org/downloads/))
- No extra libraries are needed. Tkinter comes with Python on Windows and macOS.
  (On some Linux systems: `sudo apt install python3-tk`)

### Step 1: Clone the repository

`git clone YOUR_GITHUB_REPOSITORY_LINK`

or click **Code → Download ZIP** and unzip it.

### Step 2: Install dependencies

Nothing to install. `requirements.txt` is empty because the app only uses Python's built-in libraries.

### Step 3: Run the application

`python main.py`

(On macOS/Linux you may need `python3 main.py`.)

### How to use it

1. Choose an algorithm from the **Algorithm** menu.
2. Press **▶ Start** to watch it, or **⏭ Step** to go one step at a time.
3. Change the **Speed** and **Array size** with the sliders.
4. For searching, type a **Target to find** (or leave it empty for a random one).
5. Press **📊 Compare all sorts** to compare the algorithms on the current list.

### Project structure

```
├── main.py           # GUI: drawing, buttons, animation loop
├── algorithms.py     # sorting/searching algorithms, pseudocode, Big-O info
├── requirements.txt
├── README.md
└── screenshot.png
```

## Lessons Learned

While building this project, I learned how to use **generators** (`yield`) so that an algorithm can stop after each step and the GUI can draw it. This is what makes the Pause and Step buttons possible. I also learned that `time.sleep()` freezes a Tkinter window, so I used `root.after()` to schedule each animation step instead.

Another lesson was to keep the algorithm code separate from the GUI code. Because `algorithms.py` does not use Tkinter, I could test the algorithms on their own.

**Testing approach:** I tested every sorting algorithm against Python's `sorted()` on hundreds of random lists (including empty lists and lists with repeated numbers). I tested both searches against Python's `in`. Then I tested the GUI by hand with the cases below.

### Example Test Cases

| Test Case | Expected Result | Initial Result | Final Status |
|---|---|---|---|
| Run each sort on a random list | List is sorted correctly | Successful | Pass |
| Press Reset after sorting | Original list comes back | List became **empty** | Fixed |
| Binary Search on an unsorted list | List is sorted first, with a message | Successful | Pass |
| Search for a number not in the list | "not in the list" message | Successful | Pass |
| Type letters in the custom list box | Error message, no crash | Successful | Pass |
| Type only 1 number in the custom list | Error message | Successful | Pass |
| Press Step before Start | Algorithm moves one step | Successful | Pass |
| Compare all sorts | Table and chart, all marked correct | Successful | Pass |

**Bug I found and fixed:** after pressing Reset, the list disappeared. The random numbers were created with a generator expression, and I read it twice. A generator can only be read once, so the saved copy was empty. I fixed it by turning the values into a list first.

## Opportunities

In the future, I would like to extend this application by:

- Adding more algorithms (Heap Sort, Shell Sort, Counting Sort).
- A race mode that animates two algorithms side by side.
- A quiz mode where the user predicts the next swap.
- A Step Back button that saves the history of states.
- A web version with Gradio deployed on Hugging Face Spaces.

## Wins

I am proud that every step is explained in plain language and linked to the pseudocode, so the app helps people *learn*, not just watch bars move. The **Compare all sorts** feature makes Big-O something you can see: on a reversed list, Bubble Sort does far more work than Merge Sort.

I was surprised how much a generator simplifies an animation, and finding and fixing the Reset bug made me more confident in testing my code.

## About the Developer

**Maryam Farus**

CISC-121 | Queen's University

## Acknowledgements

- Tkinter documentation: https://docs.python.org/3/library/tkinter.html
- CISC-121 course examples (Practice Notebook) for the idea of visualizing algorithms step by step.
- ADD ANY AI TOOLS OR OTHER HELP YOU USED HERE
