import os
import configparser
import urllib.request
import json
import base64

def check_gns3():
    appdata = os.environ.get("APPDATA")
    gns3_conf = os.path.join(appdata, "GNS3", "2.2", "gns3_server.ini")
    config = configparser.ConfigParser()
    config.read(gns3_conf)
    user = config.get("Server", "user", fallback="admin")
    pwd = config.get("Server", "password", fallback="")
    
    req = urllib.request.Request("http://192.168.159.1:3080/v2/projects")
    cred = base64.b64encode(f"{user}:{pwd}".encode()).decode()
    req.add_header("Authorization", f"Basic {cred}")
    
    with urllib.request.urlopen(req) as resp:
        projects = json.loads(resp.read().decode())
        print(f"Total projects: {len(projects)}")
        for p in projects:
            print(f"Project: {p['name']}, status: {p['status']}, id: {p['project_id']}")
            if p['status'] == 'opened':
                n_req = urllib.request.Request(f"http://192.168.159.1:3080/v2/projects/{p['project_id']}/nodes")
                n_req.add_header("Authorization", f"Basic {cred}")
                with urllib.request.urlopen(n_req) as n_resp:
                    nodes = json.loads(n_resp.read().decode())
                    print(f"  Nodes count: {len(nodes)}")
                    for n in nodes:
                        print(f"   - {n['name']} (status: {n['status']}, console: {n.get('console')}, console_type: {n.get('console_type')})")
                
                # Check links
                l_req = urllib.request.Request(f"http://192.168.159.1:3080/v2/projects/{p['project_id']}/links")
                l_req.add_header("Authorization", f"Basic {cred}")
                with urllib.request.urlopen(l_req) as l_resp:
                    links = json.loads(l_resp.read().decode())
                    print(f"  Links count: {len(links)}")
                    for l in links:
                        nodes_in_link = [f"{ep['node_id']}:{ep['label']['text']}" for ep in l.get('nodes', []) if 'label' in ep]
                        print(f"   - Link {l.get('link_id')[:8]}: {nodes_in_link}")

if __name__ == '__main__':
    check_gns3()
