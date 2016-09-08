from django.conf import settings
from django import forms

from django.forms.utils import flatatt
from django.utils.encoding import force_text, python_2_unicode_compatible
from django.utils.html import conditional_escape, format_html

from guru.widgets import class_options_string, append2class, AutocompleteSearch
import guru.widgets as guru_widgets

CONTENT_ADMINCSS = (
	settings.STATIC_URL + 'css/content.admin.css',
)

REDACTOR_COREJS = ( settings.STATIC_URL + 'js/redactor/redactor.js', )
# REDACTOR_CORECSS = (
#	settings.STATIC_URL + 'js/redactor/redactor.css',
#	settings.STATIC_URL + 'js/redactor/redactor.extra.css',
# )

# REDACTOR_ADMINCSS = (
#	settings.STATIC_URL + 'js/redactor/redactor.admin.css',
# )

REDACTOR_BACKBONEJS = (
	settings.STATIC_URL + 'js/content/content.editor.js',
)
REDACTOR_BASICINIT = (
	settings.STATIC_URL + 'js/content/init.redactor.basic.js',
)

JQUERY_DND = (
	settings.STATIC_URL + 'js/core/jquery.dnd.scroll.js',
)

ACE_COREJS = ( settings.STATIC_URL + 'js/ace/ace.js', )
CODE_BACKBONEJS = (
	settings.STATIC_URL + 'js/content/code.editor.js',
)



# HTML Editor - Static Assets

CONTENT_CSS = {
	'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS,
}

CONTENT_JS = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + JQUERY_DND \
	+ guru_widgets.MLIGHTBOX_JS + guru_widgets.NOTY_JS \
	+ guru_widgets.BASE_BACKBONE_JS + guru_widgets.BASE_BACKBONE_JS_ADMIN \
	+ guru_widgets.AUTOCOMPLETE_BACKBONE_JS + guru_widgets.ADMIN_BASE_FUNCTIONS


# Code Editor - Static Assets

CODE_CSS = {
	'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS,
}

CODE_JS = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + JQUERY_DND \
	+ guru_widgets.MLIGHTBOX_JS + guru_widgets.NOTY_JS \
	+ guru_widgets.BASE_BACKBONE_JS + guru_widgets.BASE_BACKBONE_JS_ADMIN \
	+ guru_widgets.AUTOCOMPLETE_BACKBONE_JS + guru_widgets.ADMIN_BASE_FUNCTIONS \
	

# Redactor Editing Widgets

class RedactorCoreWidget(forms.Textarea):

	classtag = 'redactor-edit'

	class Media:

		js = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + REDACTOR_COREJS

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
		js = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS \
			+ REDACTOR_COREJS + REDACTOR_BASICINIT


class RedactorAdminWidget(RedactorCoreWidget):
	''' Provides a Redactor HTML editing widget that is appropriate to use with the
		Django admin site
	'''

	class Media:
		css = {
			# 'all' : REDACTOR_CORECSS + guru_widgets.MLIGHTBOX_CSS \
			#	+ REDACTOR_ADMINCSS + guru_widgets.MLIGHTBOX_CSS_ADMIN,
			'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS
		}


class RedactorBackboneWidget(RedactorCoreWidget):
	''' Provides a Redactor HTML editing widget with Backbone.js content manager appropriate
		to use in HTML forms
	'''

	class Media:
		js = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS \
			+ REDACTOR_COREJS + REDACTOR_BACKBONEJS


class RedactorBackboneAdminWidget(RedactorBackboneWidget):
	''' Provides a Redactor HTML editing widget with Backbone.js content manager that is
		appropriate to use with the Django admin
	'''

	class Media:
			css = {
				# 'all' : REDACTOR_CORECSS  + guru_widgets.MLIGHTBOX_CSS \
				#	+ REDACTOR_ADMINCSS + guru_widgets.MLIGHTBOX_CSS_ADMIN,
				'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS
			}


# Code Editing Widgets


class CodeEditorCoreWidget(forms.Textarea):

	element = 'div'
	classtag = 'code-edit'
	template = '<%s{0}>{1}</%s>'

	class Media:
		js = ACE_COREJS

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

	def render(self, name, value, attrs=None):
		if value is None: value = ''
		if not attrs: attrs = {}
		# Add code language to the attribute hash
		print hasattr(self, 'code_language')
		if hasattr(self, 'code_language'):
			attrs['code-language'] = ' '.join(str(p) for p in 
				(attrs.get('code-language', ''), getattr(self, 'code_language', ''))
				if p)
		final_attrs = self.build_attrs(attrs, name=name)
		return format_html(self.template % (self.element, self.element),
			flatatt(final_attrs), force_text(value))


class CodeEditorBaseWidget(CodeEditorCoreWidget):

	class Media:
		js = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + ACE_COREJS


class CodeEditorBackboneWidget(CodeEditorBaseWidget):

	class Media: 

		js = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS \
			+ ACE_COREJS + CODE_BACKBONEJS
		css = {
			'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS,
		}


class CodeEditorBackboneAdminWidget(CodeEditorBackboneWidget): pass