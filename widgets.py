from django.conf import settings
from django import forms

from guru.widgets import class_options_string, append2class, AutocompleteSearch
import guru.widgets as guru_widgets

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
	settings.STATIC_URL + 'js/content/content.editor.js',
)
REDACTOR_BASICINIT = (
	settings.STATIC_URL + 'js/content/init.redactor.basic.js',
)

JQUERY_DND = (
	settings.STATIC_URL + 'js/jquery/jquery.dnd.scroll.js',
)


# Content Form Static Assets

CONTENT_CSS = {
	'all' : guru_widgets.MLIGHTBOX_CSS + guru_widgets.MLIGHTBOX_CSS_ADMIN
		+ guru_widgets.ADMIN_BASE_CSS,
}

CONTENT_JS = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + JQUERY_DND \
	+ guru_widgets.MLIGHTBOX_JS + guru_widgets.NOTY_JS \
	+ guru_widgets.BASE_BACKBONE_JS + guru_widgets.BASE_BACKBONE_JS_ADMIN \
	+ guru_widgets.AUTOCOMPLETE_BACKBONE_JS + guru_widgets.ADMIN_BASE_FUNCTIONS

	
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
	''' Provides a Redactor HTML editing widget that is appropriate to use in HTML forms
	'''

	class Media:
		js = REDACTOR_COREJS + REDACTOR_BASICINIT


class RedactorAdminWidget(RedactorCoreWidget):
	''' Provides a Redactor HTML editing widget that is appropriate to use with the
		Django admin site
	'''

	class Media:
		css = {
			'all' : REDACTOR_CORECSS + REDACTOR_ADMINCSS,
		}


class RedactorBackboneWidget(RedactorCoreWidget):
	''' Provides a Redactor HTML editing widget with Backbone.js content manager appropriate
		to use in HTML forms
	'''

	class Media:
		js = REDACTOR_COREJS + REDACTOR_BACKBONEJS


class RedactorBackboneAdminWidget(RedactorBackboneWidget):
	''' Provides a Redactor HTML editing widget with Backbone.js content manager that is
		appropriate to use with the Django admin
	'''

	class Media:
			css = {
				'all' : REDACTOR_CORECSS + REDACTOR_ADMINCSS,
			}