"""README File Generator"""

import os

FILE_PATH = "{path}/README.md"
README = """# {name}
![Version](https://img.shields.io/badge/Version-{version}-brightgreen.svg)
![Documentation](https://img.shields.io/badge/Documentation-UNLINKED-red.svg)

{description}

---

## Contact
Project Maintainer: {maintainer} ({contact})"""

# Builds the README based on the config
def buildREADME(config):
    """Build the README.md file based on values from the Config object"""
    """TODO: Implement this function"""
    file_path = FILE_PATH.format(path=config.path)
    content = README.format(
        name=config.name,
        version=config.version,
        description=config.description,
        maintainer=config.maintainer,
        contact=config.contact
    )
    
    with open(file_path, 'w') as f:
        f.write(content)
