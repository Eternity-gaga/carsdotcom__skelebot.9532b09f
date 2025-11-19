"""Command Builder"""

from ...common import EXT_COMMAND

COMMAND = "{pre}{extCommand}{file}{params}{post}"

def build(config, job, args, native=False):
    """Build the command that will either be executed via Docker, or on the native system"""
    """TODO: Implement this function"""
    extCommand = config.get(EXT_COMMAND, "")
    file = job.file
    params = buildParams(job.params, args)
    argParams = buildArgs(job.argParams, args)
    
    pre = "" if native else "docker run -v {cwd}:{cwd} -w {cwd} {image} ".format(
        cwd=config.cwd,
        image=config.image
    )
    post = ""
    
    return COMMAND.format(
        pre=pre,
        extCommand=extCommand,
        file=file,
        params=params + argParams,
        post=post
    )

def buildArgs(argParams, args):
    """Build the list of arguments that are passed through to the command"""

    argString = ""
    if (argParams is not None):
        for arg in argParams:
            value = args.get(arg.name.replace("-", "_"))
            if (isinstance(value, str)):
                value = f"'{value}'" if (" " in value) else value

            if (value is not None):
                argString += " {}".format(value)

    return argString

def buildParams(jobParams, args):
    """Build the list of parameters that are passed through to the command"""

    paramString = ""
    if (jobParams is not None):
        for param in jobParams:
            dash_prefix = '--' if len(param.name) > 1 else '-'
            value = args.get(param.name.replace("-", "_"), param.default)
            if (isinstance(value, str)):
                value = f"'{value}'" if (" " in value) else value

            if (param.accepts == "boolean"):
                if (value):
                    paramString += " {dash_prefix}{name}".format(dash_prefix=dash_prefix, name=param.name)
            elif (value is not None):
                if (param.accepts == "list"):
                    value = " ".join(map(str, value))
                paramString += " {dash_prefix}{name} {value}".format(dash_prefix=dash_prefix, name=param.name, value=value)

    return paramString
