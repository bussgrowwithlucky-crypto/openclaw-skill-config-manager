#!/usr/bin/env python3
"""
config-manager - Manage environment configs across projects
"""
import sys
import json
import os
from pathlib import Path

CONFIG_FILE = Path(__file__).parent / "config.json"
CONFIGS_DIR = Path(__file__).parent / "configs"

def ensure_configs_dir():
    CONFIGS_DIR.mkdir(exist_ok=True)

def load_project_config(project_name):
    """Load config for a project"""
    config_file = CONFIGS_DIR / f"{project_name}.json"
    if config_file.exists():
        with open(config_file) as f:
            return json.load(f)
    return {"project": project_name, "env_vars": {}, "files": []}

def save_project_config(project_name, config):
    """Save config for a project"""
    ensure_configs_dir()
    config_file = CONFIGS_DIR / f"{project_name}.json"
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)

def set_env_var(project_name, key, value):
    """Set an environment variable for a project"""
    config = load_project_config(project_name)
    config["env_vars"][key] = value
    save_project_config(project_name, config)
    return True

def get_env_var(project_name, key):
    """Get an environment variable"""
    config = load_project_config(project_name)
    return config["env_vars"].get(key)

def list_projects():
    """List all managed projects"""
    ensure_configs_dir()
    projects = []
    for f in CONFIGS_DIR.glob("*.json"):
        config = json.loads(f.read_text())
        projects.append({
            "name": config["project"],
            "env_count": len(config.get("env_vars", {})),
            "files": len(config.get("files", []))
        })
    return projects

def export_env_file(project_name, target_file=None):
    """Export config to .env file"""
    config = load_project_config(project_name)
    
    lines = [f"# {project_name} environment variables\n"]
    for key, value in config.get("env_vars", {}).items():
        lines.append(f'{key}="{value}"\n')
    
    target = target_file or f"{project_name}.env"
    with open(target, 'w') as f:
        f.writelines(lines)
    
    return target

def import_env_file(project_name, env_file):
    """Import from .env file"""
    path = Path(env_file)
    if not path.exists():
        return False, f"File not found: {env_file}"
    
    config = load_project_config(project_name)
    
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                # Remove quotes if present
                value = value.strip('"\'')
                config["env_vars"][key] = value
    
    save_project_config(project_name, config)
    return True, f"Imported {len(config['env_vars'])} variables"

def switch_project(project_name):
    """Activate a project's environment"""
    config = load_project_config(project_name)
    
    for key, value in config.get("env_vars", {}).items():
        os.environ[key] = value
        print(f"export {key}='{value}'")
    
    return len(config.get("env_vars", {}))

def main():
    if len(sys.argv) < 2:
        print("⚙️ Config Manager")
        print("")
        print("Usage:")
        print(f"  {sys.argv[0]} list")
        print(f"  {sys.argv[0]} set <project> <key> <value>")
        print(f"  {sys.argv[0]} get <project> <key>")
        print(f"  {sys.argv[0]} export <project> [file]")
        print(f"  {sys.argv[0]} import <project> <env_file>")
        print(f"  {sys.argv[0]} switch <project>")
        print("")
        print("Examples:")
        print(f'  {sys.argv[0]} set myproject API_KEY abc123')
        print(f'  {sys.argv[0]} export myproject .env')
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == "list":
        projects = list_projects()
        print(f"📁 Projects ({len(projects)}):")
        for p in projects:
            print(f"  {p['name']}: {p['env_count']} env vars, {p['files']} files")
    
    elif command == "set":
        if len(sys.argv) < 5:
            print("❌ Missing project, key, or value")
            sys.exit(1)
        project, key, value = sys.argv[2], sys.argv[3], sys.argv[4]
        set_env_var(project, key, value)
        print(f"✅ Set {key} for {project}")
    
    elif command == "get":
        if len(sys.argv) < 4:
            print("❌ Missing project or key")
            sys.exit(1)
        project, key = sys.argv[2], sys.argv[3]
        value = get_env_var(project, key)
        if value:
            print(f"{key}={value}")
        else:
            print(f"❌ Key not found: {key}")
    
    elif command == "export":
        if len(sys.argv) < 3:
            print("❌ Missing project name")
            sys.exit(1)
        project = sys.argv[2]
        target = sys.argv[3] if len(sys.argv) > 3 else None
        result = export_env_file(project, target)
        print(f"✅ Exported to {result}")
    
    elif command == "import":
        if len(sys.argv) < 4:
            print("❌ Missing project or file")
            sys.exit(1)
        project, env_file = sys.argv[2], sys.argv[3]
        success, msg = import_env_file(project, env_file)
        print(f"{'✅' if success else '❌'} {msg}")
    
    elif command == "switch":
        if len(sys.argv) < 3:
            print("❌ Missing project name")
            sys.exit(1)
        project = sys.argv[2]
        count = switch_project(project)
        print(f"✅ Activated {count} environment variables for {project}")
        print("   (Copy the export commands above to your shell)")
    
    else:
        print(f"❌ Unknown command: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
