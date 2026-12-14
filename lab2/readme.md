# Lab B: Building a Python Utility for Automation

## Objective

Develop a Python program that can deploy and test the three-router network topology declaratively through a single command.

## Technologies Used

1. Python
2. Docker
3. Containerlab
4. FRRouting (FRR)
5. Python `subprocess` library

## Theory

This lab focuses on automating the network architecture developed in **Lab A** using Python.

The objective is to build a Python utility that simplifies the network deployment and testing process by following a declarative approach.

The Python program will provide the following capabilities:

- Validate the Containerlab YAML topology file.
- Deploy the network topology.
- Configure routers and network interfaces.
- Configure IP addresses and static routes.
- Test network connectivity.
- Display errors and execution results.

Python's `subprocess` library will be used to execute system-level commands, allowing the program to interact with Docker and Containerlab directly.

By combining these operations, the utility will allow users to validate, deploy, configure, and test the entire network topology through a single execution.

## Hands-on

### Requirements

The following tools and libraries are required:

1. **Python** – Programming language used to develop the automation utility.
2. **subprocess** – Python standard library used to execute terminal commands.
3. **PyYAML (`yaml`)** – Python library used to parse and validate YAML topology files.
4. **Docker** – Container runtime for hosting network nodes.
5. **Containerlab** – Tool used to deploy and manage network topologies.
6. **FRRouting (FRR)** – Routing software used by the virtual routers.

### Expected Outcome

By the end of this lab, you will have developed a Python-based network automation utility capable of:

- Reading and validating a declarative YAML topology.
- Deploying a three-router network topology.
- Applying network configurations programmatically.
- Performing connectivity tests.
- Reporting configuration errors and deployment failures.

The entire workflow will be executable through a single Python command.