'''Create yaml network layout for diagramming and other processing.'''
import yaml

''' Internet, DMZ, and Core are created separately '''
clusters = ['Servers', 'Mainframe', 'Admin', 'Reception', 'OR', 'Emergency',
            'ICU', 'Lab', 'Pharmacy', 'Imaging', 'Accounts', 'HR',
            'Security', 'Wireless']
workstations = [4, 2, 2, 2, 4, 4, 4, 3, 2, 2, 2, 2, 3, 4]  #corresponds to each item in the clusters list

diagram_name = "Hospital Overview"


#diagram_direction = "left-to-right"
#diagram_direction = "top-to-bottom"
diagram_direction = "bottom-to-top"

show_workstations = True  #include workstations or not, can make the diagram busy.

    
def add_cluster(diagram_dict: dict, new_cluster: str) -> None:
    '''Add a cluster and generic network switch.'''
    #config_data["diagram"]["resources"]
    new_cluster_dict = {}
    new_of_dict = {}
    new_of_list = []
    
        
    new_cluster_dict['id'] = new_cluster[0]
    new_cluster_dict['name'] = new_cluster[1]
    new_cluster_dict['type'] = 'cluster'
    
    index = clusters.index(new_cluster_dict['name'])
    num_workstations = workstations[index]
    
    #check if it already exists
    exists = any(item.get('id') == new_cluster_dict['id'] for item in diagram_dict["diagram"]["resources"])
    print(f"Exists: {exists}")
    if exists:
        print(f"Item: {new_cluster_dict['id']} already exists, returning.")
        return
    
    switch_id = new_cluster[0] + '-' + 'switch1'
    
    
    relates_list = [{'to': 'core.core-switch1', 'direction': 'undirected', 'color': 'blue'}, {'to': 'core.core-switch2', 'direction': 'undirected', 'color': 'green'}]
        
    switch_name = new_cluster[1] + ' ' + 'Switch1'
    new_of_dict = {'id': switch_id, 'name': switch_name, 'type': 'generic.network.Switch', 'relates' : relates_list}
    
    new_of_list.append(new_of_dict)
    
    
    if show_workstations:
        print(f"Adding {num_workstations} workstations for {new_cluster_dict['id']}.")
        
        
        for i in range(1,(num_workstations+1)):
            workstation_id = 'workstation'+str(i)
            workstation_name = 'Workstation'+str(i)
            full_switch_id = new_cluster_dict['id'] + '.' + switch_id
            relates_list = [{'to': full_switch_id, 'direction': 'undirected'}]
            #print(f"SwitchID: {full_switch_id}")
            new_of_dict = {'id': workstation_id, 'name': workstation_name, 'type': 'generic.os.Windows', 'relates' : relates_list}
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
        
    new_of_dict = {'id': 'external-firewall', 'name': 'External-Firewall', 'type': 'generic.network.Firewall'}
    new_of_list.append(new_of_dict)
    new_of_dict = {'id': 'internal-firewall', 'name': 'Internal-Firewall', 'type': 'generic.network.Firewall', 'relates': [{'to': 'dmz.external-firewall', 'direction': 'undirected'}, {'to': 'core.core-switch1', 'direction': 'undirected', 'color': 'black'}]}
    #new_of_dict = {'id': 'internal-firewall', 'name': 'Internal-Firewall', 'type': 'generic.network.Firewall', 'relates': [{'to': 'dmz.external-firewall', 'direction': 'undirected'}, ]}
    new_of_list.append(new_of_dict)     
    
    new_cluster_dict['of'] = new_of_list
    
    
    
    config["diagram"]["resources"].append(new_cluster_dict)
    
    
    
    

def create_clusters(config_data: dict)-> None:
    ''' Create all of the network clusters. '''
     # Create the network clusters
    for cluster in clusters:
        print(cluster)
        cluster_name = cluster
        cluster_id = cluster.lower()
        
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
     
        
    #new_cluster = ['emergency', 'Emergeny']
    #add_cluster(config_data, new_cluster)
    
    #print_resources(config_data)
    
    write_yaml_file(config_data, outfile)
