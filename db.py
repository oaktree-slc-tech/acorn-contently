from django.db import models

from . import apisettings as capicodes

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
		