# OSPF Network Lab Automation Utility

A Python utility for deploying, validating, and testing an OSPF-based
network topology using **Containerlab**, **Docker**, and **FRRouting
(FRR)**.

The script automates the main lab workflow: it validates the topology
YAML file, deploys the lab, checks that the expected containers are
running, tests end-to-end connectivity, and performs a basic
link-failure test.

## Features

-   Validates that the supplied topology file exists and contains valid
    YAML.
-   Deploys the topology with Containerlab.
-   Displays the deployed topology information.
-   Checks whether every expected Docker container is running.
-   Tests connectivity from Linux host `l1` to `192.168.30.2`.
-   Performs a basic failure test by shutting down `eth2` on router `r3`
    and running traceroute again.

## Technologies Used

-   **Python 3** --- automation logic.
-   **PyYAML** --- parsing the Containerlab topology YAML file.
-   **subprocess** --- executing Containerlab and Docker commands.
-   **time** --- allowing time for OSPF to converge before connectivity
    testing.
-   **Containerlab** --- deploying the network topology.
-   **Docker** --- managing and inspecting containers.
-   **FRRouting (FRR)** --- providing OSPF routing functionality.

## Requirements

Install the Python dependencies:

``` bash
python3 -m pip install PyYAML psutil
```

The script imports `psutil`, although it is not currently used in the
implementation. It can be removed from the imports if it is not needed.

Ensure the following tools are installed and available in your system's
`PATH`:

-   Python 3
-   Containerlab
-   Docker
-   FRR-based router containers configured to run OSPF

The script uses `sudo` for Containerlab deployment and Docker for
container inspection and execution. Your user must have the required
permissions.

## Project Structure

A typical project layout is:

``` text
AWSProject/
├── util.py
├── clab-ospf/
│   └── topology.yaml
└── README.md
```

Adjust the topology-file path to match your actual project structure.

## Usage

Run the utility by supplying the Containerlab topology file as an
argument:

``` bash
python3 util.py clab-ospf/topology.yaml
```

General syntax:

``` bash
python3 util.py <topology_file>
```

## Execution Workflow

The utility performs the following stages:

### 1. Validate the topology

-   Checks whether the topology file exists.
-   Parses the YAML file using `yaml.safe_load()`.
-   Checks that the parsed YAML document is a dictionary.

### 2. Deploy the topology

Runs:

``` bash
sudo containerlab deploy -t <topology_file>
```

### 3. Inspect the topology

Runs Containerlab inspection using the lab name defined in the topology
file:

``` bash
sudo containerlab inspect --name <lab_name>
```

### 4. Verify running containers

For each node listed under `topology.nodes`, the script checks the
corresponding container using:

``` bash
docker inspect --format={{.State.Running}} <container_name>
```

It reports each container as running or not running.

### 5. Test end-to-end connectivity

The script waits 60 seconds to allow OSPF to converge, then runs:

``` bash
docker exec clab-<lab_name>-l1 ping -c 2 192.168.30.2
```

A successful ping indicates that the destination is reachable from `l1`.

### 6. Test link failure and route recovery

The failure test:

1.  Runs traceroute from `l1` to `192.168.30.2` to observe the normal
    path.
2.  Shuts down `eth2` on router `r3`.
3.  Runs traceroute again to observe whether traffic can use an
    alternative path.
4.  Attempts to bring `eth2` back up after a successful second
    traceroute command.

This is a basic failure experiment intended to demonstrate how routing
can respond to a link failure.

## Expected Topology Assumptions

The current implementation expects:

-   The topology contains a lab name under the top-level `name` key.
-   Nodes are defined under `topology.nodes`.
-   Linux nodes are named `l1` and `l2` where applicable.
-   Router `r3` exists and has an interface named `eth2`.
-   The destination address `192.168.30.2` is reachable from `l1`
    through the OSPF-routed network.
-   An alternative route exists when `r3`'s `eth2` interface is
    disabled.

The failure-test commands currently use the fixed lab name `clab-ospf`.
If the lab name changes, update those commands or modify the script to
derive the container names from the topology.

## Important Implementation Notes

-   The script currently uses a fixed 60-second delay before the
    connectivity test. OSPF convergence time may vary; checking OSPF
    neighbor and route state would provide a more reliable readiness
    test.
-   A successful `traceroute` command does not, by itself, prove that
    traffic followed an alternative route. Compare the normal and
    failure traceroutes, and perform a ping test after the failure.
-   The script should restore `r3`'s `eth2` interface in a `finally`
    block so that the interface is brought back up even if the failure
    test encounters an error.
-   In `deploy_topology()`, the success message is printed before the
    deployment command is executed. It should be printed only after
    `run_command()` returns success.
-   The current YAML validation checks the document type but does not
    validate all required Containerlab keys or node definitions.

## Purpose

This lab demonstrates how Python can automate network deployment and
basic validation. It combines declarative topology definition with
command execution and connectivity testing, while introducing OSPF
convergence and network-failure testing in a repeatable lab environment.
