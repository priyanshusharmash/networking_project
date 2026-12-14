class TopologyResource:
    def __init__(self,name,interfaces,routes =None):
        self.__name = name
        self.__interfaces=interfaces
        self.__routes =routes or []

    def getName(self):
        return self.__name
    def getConfig(self):
        return {
            interface : ip_address
            for interface,ip_address in self.__interfaces.items()
            
        }
    def getRoutes(self):
        return self.__routes
        
    
resources =[
    TopologyResource(
        name='clab-three-router-topology-router1',
        interfaces={'eth1':'192.168.10.1/24','eth2':'192.168.1.1/30'},
        routes =[
            {
                'destination':'192.168.20.0/24','gateway':'192.168.1.2','interface':'eth2'
            },
            {
                'destination':'192.168.30.0/24','gateway':'192.168.1.2','interface':'eth2'
            },
            {
                'destination':'192.168.2.0/30','gateway':'192.168.1.2','interface':'eth2'
            }
        ]
        ),
    TopologyResource(
        name ='clab-three-router-topology-router2',
        interfaces={'eth1':'192.168.20.1/24','eth2':'192.168.1.2/30','eth3':'192.168.2.1/30'},
        routes=[
            {
                'destination':'192.168.10.0/24','gateway':'192.168.1.1','interface':'eth2'
            },
            {
                'destination':'192.168.30.0/24','gateway':'192.168.2.2','interface':'eth3'
            }
        ]
        ),
    TopologyResource(
        name = 'clab-three-router-topology-router3',
        interfaces={'eth1':'192.168.30.1/24','eth2':'192.168.2.2/30'},
        routes=[
            {
                'destination':'192.168.10.0/24','gateway':'192.168.2.1','interface':'eth2'
            },
            {
                'destination':'192.168.20.0/24','gateway':'192.168.2.1','interface':'eth2'
            },
            {
                'destination':'192.168.1.0/30','gateway':'192.168.2.1','interface':'eth2'
            }
        ]
        ),
    TopologyResource(
        name = 'clab-three-router-topology-linux1',
        interfaces={'eth1':'192.168.10.2/24'},
        routes = [
            {
                'destination':'192.168.20.0/24','gateway':'192.168.10.1','interface':'eth1'
            },
            {
                'destination':'192.168.30.0/24','gateway':'192.168.10.1','interface':'eth1'
            },
            {
                'destination':'192.168.1.0/30','gateway':'192.168.10.1','interface':'eth1'
            },
            {
                'destination':'192.168.2.0/30','gateway':'192.168.10.1','interface':'eth1'
            }
        ]
        ),
    TopologyResource(
        name = 'clab-three-router-topology-linux2',
        interfaces = {'eth1':'192.168.20.2/24'},
        routes = [
            {
                'destination':'192.168.10.0/24','gateway':'192.168.20.1','interface':'eth1'
            },
            {
                'destination':'192.168.30.0/24','gateway':'192.168.20.1','interface':'eth1'
            },
            {
                'destination':'192.168.1.0/30','gateway':'192.168.20.1','interface':'eth1'
            },
            {
                'destination':'192.168.2.0/30','gateway':'192.168.20.1','interface':'eth1'
            }
        ]
        ),
    TopologyResource(
        name = 'clab-three-router-topology-linux3',
        interfaces={'eth1':'192.168.30.2/24'},
        routes=[
            {
                'destination':'192.168.10.0/24','gateway':'192.168.30.1','interface':'eth1'
            },
            {
                'destination':'192.168.20.0/24','gateway':'192.168.30.1','interface':'eth1'
            },
            {
                'destination':'192.168.1.0/30','gateway':'192.168.30.1','interface':'eth1'
            },
            {
                'destination':'192.168.2.0/30','gateway':'192.168.30.1','interface':'eth1'
            }
        ]
        )
]