import yaml
try: from yaml import CLoader as YamlLoader, CDumper as YamlDumper
except ImportError: from yaml import Loader as YamlLoader, Dumper as YamlDumper

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_yaml(value):
	'''	Ensure that data collected can be successfully converted to a dictionary
	'''
	try: data = yaml.load(value, Loader=YamlLoader)
	except Exception as err:
		raise ValidationError(_('Invalid YAML: %s' % err))
	