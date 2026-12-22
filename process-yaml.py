'''Create yaml network layout for diagramming and other processing.'''
import yaml

''' Internet, DMZ, and Core are created separately '''
''' DMZ is VLAN 10  192.168.10.0/24 '''


cluster_list = [{"name": "Servers", "workstations": 4, "vlan": 50, "subnet": "192.168.50.0/24"},
                {"name": "Mainframe", "workstations": 2, "vlan": 30, "subnet": "192.168.30.0/24"},
                {"name": "Admin", "workstations": 2, "vlan": 60, "subnet": "192.168.60.0/24"},
                {"name": "Reception", "workstations": 2, "vlan": 70, "subnet": "192.168.70.0/24"},
                {"name": "OR", "workstations": 2, "vlan": 80, "subnet": "192.168.80.0/24"},
                {"name": "Emergency", "workstations": 4, "vlan": 90, "subnet": "192.168.90.0/24"},
                {"name": "ICU", "workstations": 4, "vlan": 100, "subnet": "192.168.100.0/24"},
                {"name": "Lab", "workstations": 4, "vlan": 110, "subnet": "192.168.110.0/24"},
                {"name": "Pharmacy", "workstations": 2, "vlan": 120, "subnet": "192.168.120.0/24"},
                {"name": "Imaging", "workstations": 2, "vlan": 130, "subnet": "192.168.130.0/24"},
                {"name": "Accounts", "workstations": 2, "vlan": 140, "subnet": "192.168.140.0/24"},
                {"name": "HR", "workstations": 2, "vlan": 150, "subnet": "192.168.150.0/24"},
                {"name": "Security", "workstations": 3, "vlan": 160, "subnet": "192.168.160.0/24"},
                {"name": "Wireless", "workstations": 4, "vlan": 170, "subnet": "192.168.170.0/24"},
                ] #list of dictionaries, one dict per cluster
                
                
diagram_name = "Hospital Overview"


#diagram_direction = "left-to-right"
#diagram_direction = "top-to-bottom"
diagram_direction = "bottom-to-top"

show_workstations = True  #include workstations or not, can make the diagram busy.


def delete_machine(diagram_dict: dict, cluster: str, machine_name: str) -> None:
    '''Delete a machine from the dictionary.'''
    print(f"Deleting {machine_name} from {cluster}.")
    
    # find the cluster
    cluster_index = next((i for i, item in enumerate(diagram_dict['diagram']['resources']) if item.get("name").lower() == cluster.lower()), -1)
    
    #print(f"Cluster_Index: {cluster_index}")
    #print(f"Length: {len(diagram_dict['diagram']['resources'][cluster_index]['of'])}")
    
    # find the machine in the cluster
    if cluster_index != -1: 
        found_machine = False
        for machine_index, item in enumerate(diagram_dict['diagram']['resources'][cluster_index]['of']):
            #print(f"Index:  {machine_index} Item: {item}")
            
            if item.get("name").lower() == machine_name.lower():
                #print(f"Found {machine_name} at {machine_index}")
                found_machine = True
                break  #get out of the for loop
        
        if found_machine:
            #print(f"Length: {len(diagram_dict['diagram']['resources'][cluster_index]['of'])}")
            diagram_dict['diagram']['resources'][cluster_index]['of'].pop(machine_index)
            print(f"Successfully deleted machine {machine_name}.")
        else:
            print(f"Could not find machine {machine_name} to delete it.")
                
    else:
        print(f"Could not find {cluster} to delete {machine_name}.")
            
        
        
def add_machine(diagram_dict: dict, cluster: str, machine_name: str, machine_ip: str, machine_type: str) -> None:
    '''Add a machine to the dictionary.'''
    new_of_dict = {}
    
    print(f"Adding {machine_name} {machine_ip} to {cluster} of type {machine_type}.")
    
    
    machine_id = machine_name.lower()
    
    switch1 = f"{cluster}.{cluster}-switch1"
    
    
    relates_list = [{'to': switch1, 'direction': 'undirected'}]
    
    new_of_dict = {'id': machine_id, 'name': machine_name, 'type': machine_type, 'relates' : relates_list}
    
    #print(diagram_dict)
    #print(type(diagram_dict['diagram']['resources'])) #it's a list
    index = next((i for i, item in enumerate(diagram_dict['diagram']['resources']) if item.get("name").lower() == cluster.lower()), -1)
    #print(f"Index: {index}")
    
    #cluster_list = diagram_dict['diagram']['resources'][index]['of']
    #cluster_list.append(new_of_dict)
    #print(cluster_list)
    
    if index != -1:
        diagram_dict['diagram']['resources'][index]['of'].append(new_of_dict)
    else:
        print(f"Could not find {cluster}.")
    
    
    
        
def add_cluster(diagram_dict: dict, new_cluster: str) -> None:
    '''Add a cluster and generic network switch.'''
    #config_data["diagram"]["resources"]
    new_cluster_dict = {}
    new_of_dict = {}
    new_of_list = []
    
        
    new_cluster_dict['id'] = new_cluster[0]
    new_cluster_dict['name'] = new_cluster[1]
    new_cluster_dict['type'] = 'cluster'
    
    #index = clusters.index(new_cluster_dict['name'])
    #num_workstations = workstations[index]
    
    # Find the dictionary where 'name' is 'Bob'
    match = next((cluster for cluster in cluster_list if cluster.get("name") == new_cluster_dict['name']), None)
    #print(f"Match: {match}")
    
    for key in match:
        if (key != 'name') and (key != 'workstations'):
            #print(f"Key: {key}")
            new_cluster_dict[key] = match[key]
        
        
    num_workstations = match["workstations"]
    
    #check if it already exists
    exists = any(item.get('id') == new_cluster_dict['id'] for item in diagram_dict["diagram"]["resources"])
    print(f"Exists: {exists}")
    if exists:
        print(f"Item: {new_cluster_dict['id']} already exists, returning.")
        return
    
    switch_id = new_cluster[0] + '-' + 'switch1'
    
    
    relates_list = [{'to': 'core.core-switch1', 'direction': 'undirected', 'color': 'blue'}, {'to': 'core.core-switch2', 'direction': 'undirected', 'color': 'green'}]
        
    switch_name = new_cluster[1] + '-' + 'Switch1'
    new_of_dict = {'id': switch_id, 'name': switch_name, 'type': 'generic.network.Switch', 'relates' : relates_list}
    
    new_of_list.append(new_of_dict)
    
    try:
        subnet = match["subnet"]
        ip, cidr = subnet.split('/',1)
        print(f"IP:{ip} CIDR: {cidr}")
    except KeyError:
        print("Key subnet  not found.")
        ip = 0 
        cidr = 0
    
    if show_workstations:
        print(f"Adding {num_workstations} workstations for {new_cluster_dict['id']}.")
        
        
        for i in range(1,(num_workstations+1)):
            workstation_id = 'workstation'+str(i)
            workstation_name = 'Workstation'+str(i)
            
            full_switch_id = new_cluster_dict['id'] + '.' + switch_id
            relates_list = [{'to': full_switch_id, 'direction': 'undirected'}]
            #print(f"SwitchID: {full_switch_id}")
            #new_of_dict = {'id': workstation_id, 'name': workstation_name, 'type': 'generic.os.Windows', 'relates' : relates_list}
            new_of_dict = {'id': workstation_id, 'name': workstation_name, 'type': 'generic.os.Windows'}
            
            #only for IPv4 and ClassC /24 right now
            if ip != 0:
                octet1, octet2, octet3, octet4 = ip.split('.')
                #print(f"{octet1} {octet2} {octet3} Octet4 = {octet4}")
                o4int = int(octet4)
                o4int = 100 + i
                o4str = str(o4int)
                #print(o4str)
                workstation_ip = f"{octet1}.{octet2}.{octet3}.{o4str}/{cidr!s}" 
                #print(workstation_ip)
                new_of_dict["ip_addr"] = workstation_ip
            
            
            new_of_dict["relates"] = relates_list
            
            #new_of_dict = {'id': workstation_id, 'name': workstation_name, 'type': 'generic.os.Windows'}
            new_of_list.append(new_of_dict)
    
    
    new_cluster_dict['of'] = new_of_list
    diagram_dict["diagram"]["resources"].append(new_cluster_dict)
    
    
   



def create_core(config: dict) -> None:
    ''' Create the Core cluster. '''
    #check if it already exists
    exists = any(item.get('id') == 'core' for item in config["diagram"]["resources"])
    if exists:
        print(f"Item: {config['id']} already exists, returning.")
        return
        
    new_cluster_dict = {}
    of_list = []
    
    new_cluster_dict['id'] = 'core'
    new_cluster_dict['name'] = 'Core'
    new_cluster_dict['type'] = 'cluster'
            
    #core1 = {'id': 'core-switch1', 'name': 'Core-Switch1', 'type': 'generic.network.Switch', 'relates' : [{'to': 'dmz.internal-firewall', 'direction': 'undirected'}] }
    
    core2 = {'id': 'core-switch2', 'name': 'Core-Switch2', 'type': 'generic.network.Switch', 'relates' :[{'to': 'core.core-switch1', 'direction' : 'undirected'}]}
    of_list.append(core2)
    
    core1 = {'id': 'core-switch1', 'name': 'Core-Switch1', 'type': 'generic.network.Switch', 'relates' :[{'to': 'core.core-switch2', 'direction' : 'undirected'}]}
    
    of_list.append(core1)
    
    
    
    new_cluster_dict['of'] = of_list
    
    config["diagram"]["resources"].append(new_cluster_dict)
    
    
    
    

def create_internet(config: dict) -> None:
    ''' Create the Internet cluster. '''
    #check if it already exists
    exists = any(item.get('id') == 'internet' for item in config["diagram"]["resources"])
    if exists:
        print(f"Item: {config['id']} already exists, returning.")
        return
        
        
    relates_list = [{'to': 'dmz.external-firewall', 'direction': 'undirected'},]
    of_list = [{'id': 'blank-node', 'name': '', 'type': 'generic.network.Subnet', 'relates': [{'to': 'dmz.external-firewall', 'direction': 'undirected'}] }]
    
    internet_dict = {'id': 'internet', 'name': 'Internet', 'type': 'cluster', 'relates': relates_list, 'of': of_list}
    
    config["diagram"]["resources"].append(internet_dict)
    
    
    
def create_dmz(config: dict) -> None:
    ''' Create the DMZ cluster.'''
    new_cluster_dict = {}
    new_of_dict = {}
    new_of_list = []
    
    
    new_cluster_dict['id'] = 'dmz'
    new_cluster_dict['name'] = 'DMZ'
    new_cluster_dict['type'] = 'cluster'
    
    #check if it already exists
    exists = any(item.get('id') == new_cluster_dict['id'] for item in config["diagram"]["resources"])
    print(f"DMZ Exists: {exists}")
    if exists:
        print(f"Item: {new_cluster_dict['id']} already exists, returning.")
        return
    
    
    # External Firewall
    new_of_dict = {'id': 'external-firewall', 'name': 'External-Firewall', 'type': 'generic.network.Firewall', 'relates': [{'to': 'dmz.dmz-switch1', 'direction': 'undirected'}, ]}
    new_of_list.append(new_of_dict)
    
    # DMZ Switch
    #relates_list = [{'to': 'dmz.external-firewall', 'direction': 'undirected'}, {'to': 'dmz.internal-firewall', 'direction': 'undirected'}]
    relates_list = []
    new_of_dict = {'id': 'dmz-switch1', 'name': 'DMZ-switch1', 'type': 'generic.network.Switch', 'relates' : relates_list}
    new_of_list.append(new_of_dict)
        
    
    # Internal Firewall
    new_of_dict = {'id': 'internal-firewall', 'name': 'Internal-Firewall', 'type': 'generic.network.Firewall', 'relates': [{'to': 'dmz.dmz-switch1', 'direction': 'undirected'}, {'to': 'core.core-switch1', 'direction': 'undirected', 'color': 'black'}]}
    #new_of_dict = {'id': 'internal-firewall', 'name': 'Internal-Firewall', 'type': 'generic.network.Firewall', 'relates': [{'to': 'dmz.external-firewall', 'direction': 'undirected'}, ]}
    new_of_list.append(new_of_dict)     
        
    
    new_cluster_dict['of'] = new_of_list
        
    
    config["diagram"]["resources"].append(new_cluster_dict)
    
    
    
    

def create_clusters(config_data: dict)-> None:
    ''' Create all of the network clusters. '''
     # Create the network clusters
    for cluster in cluster_list:
        #print(cluster)
        cluster_name = cluster["name"]
        cluster_id = cluster_name.lower()
        
        add_cluster(config_data, [cluster_id, cluster_name])
        
    
    


def print_resources(diagram_dict: dict) -> None:
    ''' Print all of the network resources. '''
    print("RESOURCES") #list of dictionaries
    print(f"Resources Type: {type(diagram_dict['diagram']['resources'])}")
    for item in config_data["diagram"]["resources"]:
        print(type(item))
        print(item)
        print(f"{item['id']} {item['name']} {item['type']}")
        if 'of' in item:
            #print("OF")
            for asset in item['of']:
                print(f"{asset}")
                
    


def write_yaml_file(config_dict: dict, outfile: str) -> None:
    ''' Write the yaml output file. '''
    try:
        with open(outfile, 'w') as file:
            yaml.safe_dump(config_dict, file, default_flow_style=False, sort_keys=False)
    except FileNotFoundError:
        print(f"Error: The file '{outfile}' does not exist.")
        raise
    except PermissionError:
        print(f"Error: Permission denied when trying to read '{outfile}'.")
        raise
    except UnicodeDecodeError:
        print(f"Error: Could not decode '{outfile}'. Check the file encoding.")
        raise
    except OSError as e:
        # Catches other OS/hardware-related I/O issues (e.g., IsADirectoryError)
        print(f"OS error occurred while reading the file: {e}")
        raise
        
    print("YAML file written successfully!")
    


def read_yaml_file(infile: str) -> dict:
    # Reading from a YAML file
    try:
        with open(infile, "r") as file:
            config_data = yaml.safe_load(file)
    except FileNotFoundError:
        print("Error: The file was not found, creating a blank configuration.")
        config_data = {}
        create_new_config(config_data)
    except UnicodeDecodeError:
        print("Error: Could not decode the file with UTF-8 encoding.")
        raise
    except OSError as e:
        print(f"An OS or permission error occurred: {e}")
        raise

    return config_data
    
    
    
def create_new_config(config_data: dict) -> None:
    '''Create a new configuration dictionary if one doesn't exist.'''
    config_data["diagram"] = {} #dict
    config_data["diagram"]["name"] = diagram_name
    config_data["diagram"]["open"] = True
    config_data["diagram"]["direction"] = diagram_direction
    config_data["diagram"]["style"] = []
    
    config_data["diagram"]["style"] = {"graph":  {"splines":"ortho"}, "node":  {"shape":"circle"} , "edge": {"color": "#000000"} }
    config_data["diagram"]["label_resources"] = False
    
    config_data["diagram"]["resources"] = [] #list
    
    
    
#############################################
if __name__ == "__main__":
    infile = "/home/mike/diagrams-file/hospital-overview.yaml"
    outfile = infile #we are updating the file
    
    

    config_data = read_yaml_file(infile)
    
    #print(config_data)
    #keys = config_data.keys()
    #print_resources(config_data)

    create_internet(config_data)
    create_dmz(config_data)
    create_core(config_data)
    
    create_clusters(config_data)
    
    add_machine(config_data, "servers", "EMR1", "192.168.50.20/24",  "generic.os.Windows")
        
    
    add_machine(config_data, "dmz", "DNS", "192.168.10.13/24", "onprem.compute.Server")
    add_machine(config_data, "dmz", "VPN", "192.168.10.12/24", "generic.network.VPN")
    add_machine(config_data, "dmz", "IDS", "192.168.10.11/24", "onprem.compute.Server")
    add_machine(config_data, "dmz", "Proxy", "192.168.10.10/24", "onprem.network.Nginx")
    
    #new_cluster = ['emergency', 'Emergeny']
    #add_cluster(config_data, new_cluster)
    
    #print_resources(config_data)
    
    delete_machine(config_data, "lab", "Workstation2")
    
    write_yaml_file(config_data, outfile)
