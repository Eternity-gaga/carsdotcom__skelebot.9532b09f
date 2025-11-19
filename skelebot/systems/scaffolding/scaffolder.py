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
        for key, value in self.variables.items():
            key_str = f"{{{key}}}"
            if key_str in text:
                text = text.replace(key_str, value)

        return text

    def __format_config(self, config):
        return eval(self.__format_variables(str(config)))

    def __load_git_template(self, url):
        # Construct template_name (folder name) and template path
        template_name = re.sub("[:/\\.@-]+", "_", url)
        template_path = TEMPLATE_PATH.format(name=template_name)
        template_path = os.path.join(os.path.dirname(__file__), template_path)

        # Clone or pull the template from the Git URL into the template folder
        if (os.path.exists(template_path)):
            # If the template has been cloned before, just pull --rebase
            status = call(f"cd {template_path} && git pull --rebase", shell=True)
        else:
            # If the template has NOT been cloned before, clone it
            status = call(f"git clone {url} {template_path}", shell=True)

        return self.__load_template(template_name)

    def __load_template(self, name):
        template = None

        path = TEMPLATE_PATH.format(name=name)
        path = os.path.join(os.path.dirname(__file__), path)
        with open(f"{path}/template.yaml", "r", encoding="utf-8") as yaml_file:
            yaml_text = self.__format_variables(yaml_file.read())
            template = pyyaml.load(yaml_text, Loader=pyyaml.FullLoader)

        # Update file paths in the template
        for file_dict in template.get("files", []):
            file_path = file_dict["template"]
            file_dict["template"] = f"{path}/{file_path}"

        return template

    def __init__(self, existing=True):
        self.existing = existing
        self.variables = {}

    def scaffold(self):
        """Scaffold a new Dashboard Project"""
        """TODO: Implement this function"""
        # Prompt user for variables if needed
        if not self.variables:
            self.variables = promptUser()

        # Load template
        template_url = self.variables.get("template_url")
        if template_url:
            template = self.__load_git_template(template_url)
        else:
            template = self.__load_template("default")

        # Process config
        config = self.__format_config(Config(template.get("config", {})))

        # Generate standard files
        dockerfile.generate(config, self.existing)
        dockerignore.generate(config, self.existing)
        readme.generate(config, self.existing)
        yaml.generate(config, self.existing)

        # Generate template files
        for file_dict in template.get("files", []):
            component = ComponentFactory.create(file_dict["type"])
            component.generate(
                file_dict["template"],
                file_dict["target"],
                config,
                self.existing
            )

        return config
