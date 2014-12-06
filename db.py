from django.db import models

class MarkupField(models.TextField):
	'''	Database field which can be used to store markup data or source code
	'''
	def __init__(self, *args, **kwargs):
		'''	Initialize the markup field
			@input kw=markup_type (str, required): Type of markup to be stored in the model
		'''
		if not kwargs.get('markup_type'):
			raise ValueError('MarkupField: Unable to initialize model, markup_type is a required '
				+ 'input field argument.')
		self.markup_type = kwargs.pop('markup_type', None)
		super(MarkupField, self).__init__(*args, **kwargs)