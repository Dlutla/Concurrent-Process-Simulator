# Concurrent Process Simulator

A simulation tool written in Python designed to model concurrent task execution, dynamic process coordination, and load balancing using shared queues.

## Tech Stack
* Python 3
* Multiprocessing
* Inter-Process Communication (IPC)

## Key Features
* **Shared Queue Management:** Developed a multiprocessing system mimicking concurrent workers interacting through a thread-safe / process-safe queue.
* **Dynamic Work-Rest Logic:** Programmed complex simulation behaviors, including calculated breaks and dynamic work-rest cycles for individual processes.
* **Performance Evaluation:** Implemented scoring algorithms to evaluate process efficiency and productivity metrics.
* **Real-Time Data Aggregation:** Built a live statistics collection engine to track and display system performance metrics on the fly.

## Installation & Setup
1. Clone the repository:
   ```bash
   git clone https://github.com/Dlutla/Concurrent-Process-Simulator.git
   ```
2. Navigate to the project directory:
   ```bash
   cd Concurrent-Process-Simulator
   ```
3. Run the simulation:
   ```bash
   python main.py
   ```
