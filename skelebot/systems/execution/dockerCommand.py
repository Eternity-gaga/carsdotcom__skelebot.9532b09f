"""Docker Command Builder"""

EP_COMMAND = " {command} {image} {parameters}"
EX_COMMAND = " {image} /bin/bash -c \"{command}\""

class SaveCommandBuilder():
    cmd = None
    image = None

    def __init__(self, cmd, image):
        self.image = image
        self.cmd = cmd + " save"

    def set_output(self, filename):
        self.cmd += " -o {}".format(filename)
        return self

    def build(self):
        self.cmd += " {}".format(self.image)
        return self.cmd

class PushCommandBuilder():
    cmd = None

    def __init__(self, cmd, image):
        self.cmd = cmd + " push {}".format(image)

    def set_tag(self, tag):
        self.cmd += ":{}".format(tag)
        return self

    def build(self):
        return self.cmd

class RunCommandBuilder():
    cmd = None
    image = None
    entrypoint = False
    parameters = None

    def __init__(self, cmd, image):
        self.image = image
        self.cmd = cmd + " run"

    def set_name(self, name):
        self.cmd += " --name {}".format(name)
        return self

    def set_rm(self):
        self.cmd += " --rm"
        return self

    def set_entrypoint(self, parameters):
        self.parameters = parameters
        self.entrypoint = True
        self.cmd += " --entrypoint"
        return self

    def set_gpu(self):
        self.cmd += " --gpus all --ipc=host"
        return self

    def set_mode(self, mode):
        self.cmd += " -{}".format(mode)
        return self

    def set_port(self, port):
        self.cmd += " -p {}".format(port)
        return self

    def set_volume(self, volume):
        self.cmd += " -v {}".format(volume)
        return self

    def set_params(self, params):
        self.cmd += " {}".format(params)
        return self

    def build(self, command):
        if (self.entrypoint):
            job_command = EP_COMMAND.format(command=command, image=self.image, parameters=self.parameters)
            self.cmd += job_command
        else:
            job_command = EX_COMMAND.format(command=command, image=self.image)
            self.cmd += job_command

        return self.cmd

class DockerCommandBuilder:
    cmd = None

    def __init__(self, host=None):
        """Initialize the Docker command builder with optional host"""
        self.cmd = "docker"
        if host:
            self.cmd = "docker -H {}".format(host)

    def login(self, hub):
        """Create a login command for the specified hub"""
        return "{} login {}".format(self.cmd, hub)

    def build(self, image):
        """Create a build command for the specified image"""
        return "{} build -t {}".format(self.cmd, image)

    def tag(self, src, image, tag):
        """Create a tag command to tag an image"""
        return "{} tag {} {}:{}".format(self.cmd, src, image, tag)

    def save(self, image):
        """Create a save command builder for the specified image"""
        return SaveCommandBuilder(self.cmd, image)

    def push(self, image):
        """Create a push command builder for the specified image"""
        return PushCommandBuilder(self.cmd, image)

    def run(self, image):
        """Create a run command builder for the specified image"""
        return RunCommandBuilder(self.cmd, image)
