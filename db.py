from django.db import models

from . import apisettings as capicodes
from .validators import validate_yaml


class MarkupField(models.TextField):
	'''	Database field which can be used to store markup data or source code
	'''
	markup_type = capicodes.API_CONTENT_MARKUP_DEFAULT

	def __init__(self, *args, **kwargs):
		'''	Initialize the markup field
			@input kw=markup_type (str, required): Type of markup to be stored in the model
		'''
		self.markup_type = kwargs.pop('markup_type', self.markup_type)
		super(MarkupField, self).__init__(*args, **kwargs)


class YamlMarkupField(MarkupField):
	''' Database field which can be used to store and parse YAML markup data
	'''
	default_validators = list(getattr(MarkupField, 'default_validators', [])) + [validate_yaml]
	markup_type = 'yaml'

	def __init__(self, *args, **kwargs):
		super(YamlMarkupField, self).__init__(*args, **kwargs)