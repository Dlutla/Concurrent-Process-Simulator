# 🔄 Concurrent Process Simulator

A simulation tool written in Python designed to model concurrent task execution, dynamic process coordination, and load balancing using shared queues.

## Tech Stack
* Python 3
* Multiprocessing & Inter-Process Communication (IPC)
* PrettyTable (for CLI formatting)

## Key Features
* **Shared Queue Management:** Developed a multiprocessing system mimicking concurrent workers interacting through a process-safe queue.
* **Dynamic Work-Rest Logic:** Programmed complex simulation behaviors, including calculated breaks and dynamic work-rest cycles for individual processes.
* **Performance Evaluation:** Implemented scoring algorithms to evaluate process efficiency and productivity metrics.
* **Real-Time Data Aggregation:** Built a live statistics collection engine to track and display system performance metrics on the fly using structured CLI tables.

## Installation & Setup

Follow these steps to set up and run the simulator locally:

### 1. Clone the repository
```bash
git clone https://github.com/Dlutla/Concurrent-Process-Simulator.git
cd Concurrent-Process-Simulator
```

### 2. Create and activate a virtual environment
* **On Windows:**
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```
* **On macOS/Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the simulation
```bash
python main.py
```
