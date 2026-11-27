"""
Feature 4: Marketplace Plugins Bundler
Bundles MCP servers, rules, and custom agents into a single unified install package.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import os
import json
import yaml

@dataclass
class MarketplacePluginManifest:
    name: str
    version: str
    description: str
    author: str
    mcp_servers: List[Dict[str, Any]] = field(default_factory=list)
    rules: List[str] = field(default_factory=list) # Markdown rule content
    agents: List[Dict[str, Any]] = field(default_factory=list)

class MarketplaceBundler:
    @staticmethod
    def create_bundle(manifest: MarketplacePluginManifest, output_dir: str) -> str:
        """Compiles the manifest into a standard Antigravity plugin structure."""
        bundle_dir = os.path.join(output_dir, manifest.name)
        os.makedirs(os.path.join(bundle_dir, "rules"), exist_ok=True)
        os.makedirs(os.path.join(bundle_dir, "agents"), exist_ok=True)
        os.makedirs(os.path.join(bundle_dir, "mcp"), exist_ok=True)

        # 1. Write plugin.json
        plugin_meta = {
            "name": manifest.name,
            "version": manifest.version,
            "description": manifest.description,
            "author": manifest.author,
            "mcpServers": {s["name"]: s for s in manifest.mcp_servers},
            "components": {
                "rules": len(manifest.rules),
                "agents": len(manifest.agents),
                "mcp": len(manifest.mcp_servers)
            }
        }
        with open(os.path.join(bundle_dir, "plugin.json"), "w") as f:
            json.dump(plugin_meta, f, indent=2)

        # 2. Write Rules
        for idx, rule_text in enumerate(manifest.rules):
            rule_path = os.path.join(bundle_dir, "rules", f"rule_{idx+1}.md")
            with open(rule_path, "w") as f:
                f.write(rule_text)

        # 3. Write Subagents
        for ag in manifest.agents:
            ag_path = os.path.join(bundle_dir, "agents", f"{ag['name']}.json")
            with open(ag_path, "w") as f:
                json.dump(ag, f, indent=2)

        return bundle_dir

    @staticmethod
    def validate_plugin(bundle_dir: str) -> Dict[str, Any]:
        """Validates plugin integrity against Antigravity plugin specification."""
        meta_file = os.path.join(bundle_dir, "plugin.json")
        if not os.path.exists(meta_file):
            return {"valid": False, "error": "Missing plugin.json"}
        with open(meta_file, "r") as f:
            meta = json.load(f)

        rules_dir = os.path.join(bundle_dir, "rules")
        agents_dir = os.path.join(bundle_dir, "agents")
        rules_count = len(os.listdir(rules_dir)) if os.path.exists(rules_dir) else 0
        agents_count = len(os.listdir(agents_dir)) if os.path.exists(agents_dir) else 0

        return {
            "valid": True,
            "name": meta.get("name"),
            "version": meta.get("version"),
            "rules_count": rules_count,
            "agents_count": agents_count,
            "mcp_count": len(meta.get("mcpServers", {}))
        }
