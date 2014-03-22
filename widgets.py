from django.conf import settings
from guru.widgets import class_options_string, append2class, AutocompleteSearch
from django import forms

REDACTOR_COREJS = (
	settings.STATIC_URL + 'js/jquery/jquery-min.js',
	settings.STATIC_URL + 'js/jquery/underscore-min.js',
	settings.STATIC_URL + 'js/jquery/backbone-min.js',
	settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
	settings.STATIC_URL + 'js/jquery/guru.ajax-init.js',
	settings.STATIC_URL + 'js/redactor/redactor.js',
)
REDACTOR_CORECSS = (
	settings.STATIC_URL + 'js/redactor/redactor.css',
	settings.STATIC_URL + 'js/redactor/redactor.extra.css',
	settings.STATIC_URL + 'js/mlightbox/css/mlightbox.css',
	settings.STATIC_URL + 'js/mlightbox/css/mlightbox.animate.css',
)
REDACTOR_ADMINCSS = (
	settings.STATIC_URL + 'js/redactor/redactor.admin.css',
	settings.STATIC_URL + 'js/mlightbox/css/admin.lightbox.css',
)

REDACTOR_BACKBONEJS = (
	settings.STATIC_URL + 'js/content/cms.base.js',
	settings.STATIC_URL + 'js/content/cms.category.js',
	settings.STATIC_URL + 'js/content/content.editor.js',
)
REDACTOR_BASICINIT = (
	settings.STATIC_URL + 'js/content/init.redactor.basic.js',
)

	
class RedactorCoreWidget(forms.Textarea):

	classtag = 'redactor-edit'

	class Media :

		js = REDACTOR_COREJS
		css = {
			'all' : REDACTOR_CORECSS,
		}

	def __init__(self, *args, **kwargs):

		# Add redactor-edit to the class list
		if kwargs.get('attrs'):
			if kwargs.get('attrs').get('class'):
				pclass = kwargs.get('attrs').get('class')
			else: pclass = ''
			classlist = ' '.join((pclass, self.classtag))
		else:
			kwargs['attrs'] = {}
			classlist = self.classtag
		kwargs['attrs']['class'] = classlist

		# Initialize the widget
		super(forms.Textarea, self).__init__(*args, **kwargs)


class RedactorWidget(RedactorCoreWidget):

	class Media:
		js = REDACTOR_COREJS + REDACTOR_BASICINIT


class RedactorAdminWidget(RedactorCoreWidget):

	class Media:
		css = {
			'all' : REDACTOR_CORECSS + REDACTOR_ADMINCSS,
		}


class RedactorBackboneWidget(RedactorCoreWidget):

	class Media:
		js = REDACTOR_COREJS + REDACTOR_BACKBONEJS