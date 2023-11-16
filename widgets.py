import six

import django
from django.conf import settings
from django import forms

from django.forms.utils import flatatt
if django.VERSION[0] >= 4:
	from django.utils.encoding import force_str as force_text
else: from django.utils.encoding import force_text
from django.utils.html import conditional_escape, format_html

from guru.widgets import class_options_string, append2class, AutocompleteSearch
import guru.widgets as guru_widgets

CONTENT_ADMINCSS = (
	settings.STATIC_URL + 'css/content.admin.css',
)

REDACTOR_COREJS = ( settings.STATIC_URL + 'js/redactor/redactor.js', )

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
	+ guru_widgets.MLIGHTBOX_JS + guru_widgets.BASE_BACKBONE_JS + guru_widgets.BASE_BACKBONE_JS_ADMIN \
	+ guru_widgets.NOTIFICATIONS_JS + guru_widgets.AUTOCOMPLETE_BACKBONE_JS + guru_widgets.ADMIN_BASE_FUNCTIONS


# Code Editor - Static Assets

CODE_CSS = {
	'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS,
}

CODE_JS = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + JQUERY_DND \
	+ guru_widgets.MLIGHTBOX_JS + guru_widgets.NOTIFICATIONS_JS \
	+ guru_widgets.BASE_BACKBONE_JS + guru_widgets.BASE_BACKBONE_JS_ADMIN \
	+ guru_widgets.AUTOCOMPLETE_BACKBONE_JS + guru_widgets.ADMIN_BASE_FUNCTIONS \


# Text-Area Based Widgets

class TextAreaAttributesMixin(object):
	'''	Mixin which can be used to add a `classtag` property to the attributes of a 
		textarea widget.
	'''
	classtag = ''
	class_attr = 'class'

	def initClassTag(self, attrs):
		pclass = attrs.get(self.class_attr) or ''

		# Ensure taht class tag is incldued in attrs
		if self.classtag not in pclass:
			pclass = ' '.join((pclass, self.classtag))

		# Ensure that class attribute is in the attrs hash
		if attrs.get(self.class_attr) is None:
			attrs[self.class_attr] = pclass
	

# Redactor Editing Widgets

class RedactorCoreWidget(TextAreaAttributesMixin, forms.Textarea):

	classtag = 'redactor-edit'

	class Media:

		js = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS + REDACTOR_COREJS

	def __init__(self, *args, **kwargs):

		# Retrieve reference to attrs, ensure class tag is available in attrs hash
		attrs = kwargs.get('attrs') or {}
		self.initClassTag(attrs)
		if kwargs.get('attrs') is None:
			kwargs['attrs'] = attrs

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
				'all' : guru_widgets.ADMIN_BASE_CSS + CONTENT_ADMINCSS
			}


# Code Editing Widgets


class CodeEditorCoreWidget(TextAreaAttributesMixin, forms.Textarea):
	'''	Django admin widget which can be used to render and edit source code. Provides a
		`classtag` property which can be used to specify the primary JS selector attribute.
	'''
	classtag = 'code-edit'

	# Django 1.11 Render System Properties
	template_name = 'content/forms/widgets/ace-editor.html'

	# Legacy rendering options
	element = 'div'
	legacy_template = '<%s{0}>{1}</%s>'

	# Editor code properties
	code_language = None
	code_language_attr = 'code-language'	

	class Media:
		js = ACE_COREJS

	def __init__(self, *args, **kwargs):

		# Populate the code language from keyword arguments
		self.code_language = kwargs.pop('code_language', self.code_language)

		# Retrieve references to widget attrs and class-list, create defaults if not present
		attrs = kwargs.get('attrs') or {}
		self.initClassTag(attrs)
		if kwargs.get('attrs') is None:
			kwargs['attrs'] = attrs

		# Initialize the widget
		super(forms.Textarea, self).__init__(*args, **kwargs)

	def initCodeAttrs(self, attrs):
		'''	Add widget code attrs to the hash
		'''
		# Add code language to the attribute hash
		if getattr(self, 'code_language', None):
			attrs[self.code_language_attr] = ' '.join(str(p) for p in 
				(attrs.get(self.code_language_attr, ''), getattr(self, 'code_language', ''))
				if p)

	def render_legacy(self, *args, **kwargs):
		'''	Render Code Editor Widget for Django 1.10 and lower
		'''
		# Retrieve field name and field values
		if args: fname, fvalue = args
		else: fname, fvalue = kwargs.get('name'), kwargs.get('value')

		# Provide default values for value/attributes
		if fvalue is None: fvalue = ''
		attrs = kwargs.get('attrs') or {}
		
		# Build final attributes/render widget
		return format_html(self.legacy_template % (self.element, self.element),
			flatatt(self.build_attrs(attrs, name=name)), force_text(fvalue))

	def render(self, *args, **kwargs):
		'''	Render Code Editor Widget
		'''
		# Add code-attrs to hash
		attrs = kwargs.get('attrs') or {}
		self.initCodeAttrs(attrs)
		if kwargs.get('attrs') is None:
			kwargs['attrs'] = attrs

		# Force field value to text 
		kwargs['value'] = force_text(kwargs.get('value', '') or '')

		# Render widget using pre-1.11 Python string template (legacy/deprecated)
		if django.VERSION < (1, 11):			
			return self.render_legacy(*args, **kwargs)

		return super(CodeEditorCoreWidget, self).render(*args, **kwargs)
		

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