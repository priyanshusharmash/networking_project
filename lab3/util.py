import psutil
import subprocess
import sys
from pathlib import Path
import yaml
import time

GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
BOLD = '\033[1m'
RESET = '\033[0m'


def validate_topology(topology_file):
    print(f"{BOLD}{BLUE}[1]Validating topology...{RESET}")
    if not Path(topology_file).is_file():
        print(f"{RED}ERROR: Topology file don't exists!{RESET}")
        return None
    try:
        with open(topology_file) as file:
            topology = yaml.safe_load(file)
    except yaml.error.YAMLError:
        print(f"{RED}ERROR: Invalid YAML structure!{RESET}")
        return None
    if not isinstance(topology,dict):
        print(f"{RED}ERROR: Topology should contain valid nodes!{RESET}")
        return None
    print(f"{GREEN}Success: Topology validation passed.{RESET}")
    return topology


def run_command(command,capture_output):
    print(f"{BOLD}{BLUE}Executing : {' '.join(command)}{RESET}")
    try:
        result = subprocess.run(
            args=command,
            stdout=None if capture_output else subprocess.DEVNULL,
            stderr=None if capture_output else subprocess.DEVNULL,
            text=True,
        )
    except FileNotFoundError:
        print(f"{RED}ERROR: Command not found: {command[0]}{RESET}")
        return False
    if result.returncode != 0:
        print(f"{RED}ERROR: Command failed with error code {result.returncode}{RESET}")
        return False
    return True


def deploy_topology(topology_file):
    print(f"{BOLD}{BLUE}[2] Deploying containerlab topology...{RESET}")
    command = [
        'sudo','containerlab','deploy','-t',topology_file
    ]
    print(f"{GREEN}SUCCESS: Topology deployed.{RESET}")
    return run_command(command,False)


def show_topology(topology):
    name = topology['name']
    command = ['sudo','containerlab','inspect','--name',name]
    return run_command(command,True)


def verify_running_containers(topology,topology_file):
    print(f"\n{BOLD}{BLUE}[3] Checking Expected Containers...{RESET}")
    lab_name = topology.get('name', Path(topology_file).stem)
    nodes = topology['topology']['nodes']
    all_running = True
    for node in nodes:
        container_name = f"clab-{lab_name}-{node}"
        command = [
                "docker",
                "inspect",
                "--format={{.State.Running}}",
                container_name
        ]

        result = subprocess.run(
            args=command,
            capture_output=True,
            text=True
        )

        if result.returncode == 0 and result.stdout.strip() == "true":

            print(f"{GREEN}[RUNNING] {container_name}{RESET}")

        else:

            print(f"{RED}[NOT RUNNING] {container_name}{RESET}")
            all_running = False

    return all_running


def test_connection(topology: dict):
    name = topology["name"]
    print(f"\n{BOLD}{BLUE}[4] Testing connection between L1 and L2...{RESET}")
    print(f'{YELLOW}Waiting for OSPF to settle...{RESET}')
    time.sleep(60)
    command = [
        "docker", "exec", f"clab-{name}-l1",
        "ping", "-c", "2", "192.168.30.2",
    ]
    if run_command(command, False):
        print(f"{GREEN}Connection successful!{RESET}")
        return True

    print(f"{RED}ERROR: 192.168.30.2 not reachable from clab-{name}-l1 after {RESET}")
    return False


def test_faliure():
    print(f'{BOLD}{BLUE}[5] Testing failure..{RESET}')
    print('Normal route from l1 to l2:')
    command = ['docker','exec','clab-ospf-l1','sh','-c','traceroute 192.168.30.2']
    normal_route = run_command(command,True)
    if not normal_route:
        return False
    print(f'Disabling eth2 of r3...')
    disable_command = ['docker','exec','clab-ospf-r3','sh','-c','ip link set eth2 down']
    failure_command = run_command(disable_command,True)
    if not failure_command:
        return False
    print(f'Again Testing for alternative route...')
    failure_test_res = run_command(command,True)
    if failure_test_res:
        print(f"{GREEN}SUCCESS! Failure test passed.")
        enable_command = ['docker','exec','clab-ospf-r3','sh','-c','ip link set eth2 up']
        run_command(enable_command,False)
    else: return False


def main():
    
    if len(sys.argv) != 2:
        print(f"{YELLOW}USAGE: python util.py <topology_file> {RESET}")
        exit(1)

    topology_file = sys.argv[1]

    topology = validate_topology(topology_file)
    if topology is None:
        exit(1)

    if not deploy_topology(topology_file):
        print(f"{RED}ERROR: Deployment failed!{RESET}")
        exit(1)

    if show_topology(topology) is False:
        exit(1)

    if verify_running_containers(topology,topology_file) is False:
        exit(1)

    if test_connection(topology) is False:
        exit(1)

    if test_faliure() is False:
        exit(1)

    print(f"{BOLD}{GREEN}SUCCESS: Topology working!")

if __name__ == "__main__":
    main()