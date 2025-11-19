"""Scaffolder System"""

import os
import re
from subprocess import call

import yaml as pyyaml

from ...objects.config import Config
from ...components.componentFactory import ComponentFactory
from ...systems.generators import dockerfile, dockerignore, readme, yaml
from ...common import TEMPLATES, TEMPLATE_PATH
from .prompt import promptUser

class Scaffolder:
    existing = None
    variables = None

    def __format_variables(self, text):
        """Format template variables in text with actual values"""
        if not self.variables:
            return text
        for key, value in self.variables.items():
            placeholder = f"{{{{{key}}}}}"
            text = text.replace(placeholder, str(value))
        return text

    def __format_config(self, config):
        """Format configuration data for scaffolding"""
        if isinstance(config, str):
            try:
                config = pyyaml.safe_load(config)
            except pyyaml.YAMLError:
                config = {}
        elif not isinstance(config, dict):
            config = {}
        return Config(config)

    def __load_git_template(self, url):
        """Load a template from a git repository"""
        temp_dir = os.path.join(TEMPLATE_PATH, "temp_git_template")
        if os.path.exists(temp_dir):
            call(["rm", "-rf", temp_dir])
        call(["git", "clone", url, temp_dir])
        return temp_dir

    def __load_template(self, name):
        """Load a local template by name"""
        template_path = os.path.join(TEMPLATE_PATH, name)
        if not os.path.exists(template_path):
            raise ValueError(f"Template '{name}' not found")
        return template_path

    def __init__(self, existing=True):
        """Initialize the Scaffolder instance"""
        self.existing = existing
        self.variables = {}
        if not os.path.exists(TEMPLATE_PATH):
            os.makedirs(TEMPLATE_PATH)

    def scaffold(self):
        """Scaffold a new Dashboard Project"""
        config = promptUser()
        self.variables = config.get("variables", {})
        
        template_source = config.get("template", {}).get("source")
        if template_source.startswith("git+"):
            template_dir = self.__load_git_template(template_source[4:])
        else:
            template_dir = self.__load_template(template_source)
        
        # Generate standard files
        dockerfile.generate(self.variables)
        dockerignore.generate(self.variables)
        readme.generate(self.variables)
        yaml.generate(self.__format_config(config))
        
        return {
            "status": "success",
            "message": "Project scaffolded successfully",
            "directory": os.getcwd()
        }
