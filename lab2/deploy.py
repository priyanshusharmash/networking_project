import yaml
import subprocess
import sys
from pathlib import Path
from topology_resource import TopologyResource
from topology_resource import resources

GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
BOLD = '\033[1m'
RESET = '\033[0m'


def validate_topology(topology_file):

    print(f"\n{BOLD}{BLUE}[1] Validating Topology File...{RESET}")

    if not Path(topology_file).is_file():
        print(f"{RED}ERROR: Topology file doesn't exist.{RESET}")
        return None

    try:
        with open(topology_file, 'r') as file:
            topology = yaml.safe_load(file)

    except yaml.YAMLError as error:
        print(f"{RED}ERROR: Invalid YAML file: {error}{RESET}")
        return None

    if not isinstance(topology, dict):
        print(f"{RED}ERROR: Topology must contain valid nodes!{RESET}")
        return None

    print(f"{GREEN}SUCCESS: Topology validation passed!{RESET}")

    return topology


def run_command(command):

    print(f"\n{BOLD}{BLUE}Executing: {' '.join(command)}{RESET}")

    result = subprocess.run(
        args=command,
        capture_output=True,
        text=True
    )

    if result.stdout:
        print(result.stdout)

    if result.stderr:
        print(result.stderr)

    if result.returncode != 0:
        print(
            f"{RED}ERROR: Command failed "
            f"with error code: {result.returncode}{RESET}"
        )
        return False

    return True


def deploy_topology(topology_file):

    print(f"\n{BOLD}{BLUE}[2] Deploying Containerlab Topology...{RESET}")

    command = [
        "sudo",
        "containerlab",
        "deploy",
        "-t",
        topology_file
    ]

    return run_command(command=command)


def check_containers(topology, topology_file):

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


def configure_devices(configuration: list[TopologyResource]):

    print(f"\n{BOLD}{BLUE}[4] Configuring Network Devices...{RESET}")

    for resource in configuration:

        container_name = resource.getName()
        interfaces = resource.getConfig()
        routes = resource.getRoutes()

        print(f"\n{YELLOW}Configuring {container_name}...{RESET}")

        for interface, ip_address in interfaces.items():

            activate_interface = run_command([
                'docker',
                'exec',
                container_name,
                'ip',
                'link',
                'set',
                'up',
                interface
            ])

            if activate_interface == False:
                return False

            set_ip = run_command([
                'docker',
                'exec',
                container_name,
                'ip',
                'addr',
                'add',
                ip_address,
                'dev',
                interface
            ])

            if set_ip == False:
                return False

            print(
                f"{GREEN}SUCCESS: {ip_address} assigned "
                f"to {interface}{RESET}"
            )

        for route in routes:

            result = run_command([
                'docker',
                'exec',
                container_name,
                'ip',
                'route',
                'add',
                route['destination'],
                'via',
                route['gateway'],
                'dev',
                route['interface']
            ])

            if result == False:
                return False

            print(
                f"{GREEN}SUCCESS: Route to "
                f"{route['destination']} configured.{RESET}"
            )

    print(f"\n{GREEN}{BOLD}SUCCESS: All resources configured!{RESET}")

    return True


def test_connections(resources: list[TopologyResource]):

    print(
        f"\n{BOLD}{BLUE}"
        f"[5] Testing Network Connectivity..."
        f"{RESET}"
    )

    for resource1 in resources:

        container_name = resource1.getName()

        print(
            f"\n{YELLOW}Testing connections from "
            f"{container_name}...{RESET}"
        )

        for resource2 in resources:

            if resource2.getName() == container_name:
                continue

            ip_addresses = [
                ip_address.split('/')[0]
                for eth, ip_address in resource2.getConfig().items()
            ]

            for ip in ip_addresses:

                print(
                    f"\n{BOLD}Testing connectivity to "
                    f"{ip} from {container_name}...{RESET}"
                )

                result = run_command([
                    'docker',
                    'exec',
                    container_name,
                    'ping',
                    '-c',
                    '2',
                    ip
                ])

                if result == False:

                    print(
                        f"\n{RED}ERROR: {ip} not reachable "
                        f"from {container_name.split('-')[-1]}{RESET}"
                    )

                    return False

                print(
                    f"\n{GREEN}SUCCESS: {ip} reachable "
                    f"from {container_name.split('-')[-1]}{RESET}"
                )

    print(
        f"\n{GREEN}{BOLD}"
        f"SUCCESS: All connections passed!"
        f"{RESET}"
    )

    return True


def main():

    if len(sys.argv) != 2:

        print(
            f"{YELLOW}USAGE: "
            f"python3 deploy.py <topology.yml>{RESET}"
        )

        sys.exit(1)

    topology_file = sys.argv[1]

    topology = validate_topology(topology_file=topology_file)

    if topology is None:
        sys.exit(1)

    if not deploy_topology(topology_file):

        print(f"\n{RED}Deployment FAILED!{RESET}")
        sys.exit(1)

    if check_containers(topology, topology_file):

        print(f"\n{GREEN}SUCCESS: All containers are running.{RESET}")

    else:

        print(f"\n{RED}WARNING: Some containers are NOT RUNNING.{RESET}")
        sys.exit(1)

    if configure_devices(configuration=resources) == False:

        print(
            f"\n{RED}ERROR: Can't configure one or more devices. "
            f"Please check logs.{RESET}"
        )

        sys.exit(1)

    if test_connections(resources=resources) == False:

        print(f"\n{RED}ERROR: Some connections are not working.{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()