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

class RunCommandBuilder:
    cmd = None
    image = None
    entrypoint = False
    parameters = None

    def __init__(self, cmd, image):
        self.cmd = cmd + " run"
        self.image = image
        self.parameters = ""

    def set_name(self, name):
        self.parameters += " --name {}".format(name)
        return self

    def set_rm(self):
        self.parameters += " --rm"
        return self

    def set_entrypoint(self, parameters):
        self.entrypoint = True
        self.parameters += " --entrypoint {}".format(parameters)
        return self

    def set_gpu(self):
        self.parameters += " --gpus all"
        return self

    def set_mode(self, mode):
        self.parameters += " --{}".format(mode)
        return self

    def set_port(self, port):
        self.parameters += " -p {}".format(port)
        return self

    def set_volume(self, volume):
        self.parameters += " -v {}".format(volume)
        return self

    def set_params(self, params):
        self.parameters += " {}".format(params)
        return self

    def build(self, command):
        if self.entrypoint:
            return self.cmd + EX_COMMAND.format(
                image=self.image,
                command=command
            )
        else:
            return self.cmd + EP_COMMAND.format(
                command=command,
                image=self.image,
                parameters=self.parameters
            )

class DockerCommandBuilder():
    cmd = None

    def __init__(self, host=None):
        self.cmd = "docker"
        if host is not None:
            print("Executing Docker on Host {}".format(host))
            self.cmd += " -H {}".format(host)

    def login(self, hub):
        self.cmd += " login {}".format(hub)
        return self.cmd

    def build(self, image):
        self.cmd += " build -t {} .".format(image)
        return self.cmd

    def tag(self, src, image, tag):
        self.cmd += " tag {src} {image}:{tag}".format(src=src, image=image, tag=tag)
        return self.cmd

    def save(self, image):
        return SaveCommandBuilder(self.cmd, image)

    def push(self, image):
        return PushCommandBuilder(self.cmd, image)

    def run(self, image):
        return RunCommandBuilder(self.cmd, image)
