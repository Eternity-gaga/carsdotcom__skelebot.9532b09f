"""Job Class"""

from schema import Schema, And, Or, Optional
from .skeleYaml import SkeleYaml
from .param import Param
from .arg import Arg

class Job(SkeleYaml):
    """
    Job Class

    Config class that defines a job in a Skelebot project via the config yaml file
    """
    schema = Schema({'name': And(str, error="Job 'name' must be a String"),
        'source': And(str, error="Job 'source' must be a String"), Optional
        ('mode'): And(str, error="Job 'mode' must be a String"), Optional(
        'native'): And(str, Or('always', 'never', 'optional'), error=
        "Job 'native' must be one of: 'always', 'never', 'optional'"),
        Optional('host'): And(str, error="Job 'host' must be a String"),
        'help': And(str, error="Job 'help' must be a String"), Optional(
        'args'): And(list, error="Job 'args' must be a List"), Optional(
        'params'): And(list, error="Job 'params' must be a List"), Optional
        ('ignores'): And(list, error="Job 'ignores' must be a List"),
        Optional('mappings'): And(list, error=
        "Job 'mappings' must be a List"), Optional('ports'): And(list,
        error="'ports' must be a List")}, ignore_extra_keys=True)
    name = None
    source = None
    mode = None
    native = None
    host = None
    help = None
    args = None
    params = None
    ignores = None
    mappings = None
    ports = None

    def __init__(self, name=None, source=None, mode=None, native=None, host
        =None, help=None, args=None, params=None, ignores=None, mappings=
        None, ports=None):
        """Initialize the job object with all provided optional attributes"""
        self.name = name
        self.source = source
        self.mode = mode
        self.native = native
        self.host = host
        self.help = help
        self.args = args
        self.params = params
        self.ignores = ignores
        self.mappings = mappings
        self.ports = ports

    @classmethod
    def load(cls, config):
        """
        Defines the customer manner in which the object is loaded from a Dict due to the nature of
        args and params needing to be loaded differently since they are lists of objects that need
        to be instantiated
        """
        args = None
        if 'args' in config:
            args = [Arg.load(arg) for arg in config['args']]
            
        params = None
        if 'params' in config:
            params = [Param.load(param) for param in config['params']]
            
        return cls(
            name=config.get('name'),
            source=config.get('source'),
            mode=config.get('mode'),
            native=config.get('native'),
            host=config.get('host'),
            help=config.get('help'),
            args=args,
            params=params,
            ignores=config.get('ignores'),
            mappings=config.get('mappings'),
            ports=config.get('ports')
        )
