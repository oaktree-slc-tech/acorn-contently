import copy, logging, six

from django import forms
from django.conf import settings

from django.contrib.sites.models import Site
from django.core.urlresolvers import reverse

from django.forms.models import BaseInlineFormSet, inlineformset_factory

from guru.errors import OperationError, ConfigurationError
import guru.widgets as guru_widgets
import guru.forms as guru_forms
from guru.db import model_fields

from .db import MarkupField
from . import widgets as content_widgets
from .widgets import CONTENT_CSS, CONTENT_JS, CODE_CSS, CODE_JS

logger = logging.getLogger(__name__)


class CategoryForm(forms.ModelForm):

	class Media:
		css = {
			'all' : (settings.STATIC_URL + 'css/base/admin.guru.base.css',)
		}

	title = forms.CharField(widget=forms.TextInput(
		attrs={'placeholder':'Category title'}))
	site = forms.ModelMultipleChoiceField(queryset = Site.objects.all(),
		widget = forms.CheckboxSelectMultiple())
	url_stub = forms.CharField(label="Category URL", widget=forms.TextInput(
		{'placeholder' : 'Category shortcode'}))


class ArticleForm(guru_forms.BackboneModelForm):
	''' Article validation form appropriate for use with Contently
		simple content models

		@property category_model (content.models.SiteCategory child) : 
			A SiteCategory child model to be used for classifying article content
	'''
	category_model = None

	class Media:
		css = content_widgets.CONTENT_CSS
		js = content_widgets.CONTENT_JS

	class Meta:
		widgets = {
			'published' : guru_widgets.BackboneGuruSwitch,
		}


class ContentBlockArticleForm(ArticleForm):
	''' Article validation form appropriate for use with Contently content block models
	'''

	def __init__(self, *args, **kwargs):
		''' Initialize the model form: create contentblock forms for validating page content,
			retrieve page content data and store for later validation
		'''
		# Instantiate base model form
		super(ContentBlockArticleForm, self).__init__(*args, **kwargs)
		self.contentblock_modelforms = {}
		self.contentblock_validforms = {}
		self.pagecontent = []
		self.opdetails = {}
		
		# Verify that there are content models attached to the form
		contentblock_models = getattr(self._meta.model, 'content_models', {})
		if not contentblock_models:
			raise ConfigurationError('No content models have been attached to the form')
		
		# Create model forms for the content block models
		for ctype in contentblock_models:
			contentblock_modelform = self.createContentBlockForm(ctype, contentblock_models.get(ctype))
			self.contentblock_modelforms[ctype] = contentblock_modelform
		
		# Retrieve page content data
		try: self.pagecontent = sorted(args[0].get('content', []), key=lambda c: c.get('order', 0))
		except: self.pagecontent = []

	def contentBlockLinkField(self, cmodel):
		''' Retrieve name of field which links content and parent model
			@input cmodel: Content block model for which the link fieldname should be retrieved
		'''
		clink_fieldname = None
		clinks = [fname for fname in cmodel.rel_fieldnames]	
		if len(clinks) > 1:
			raise OperationError('Found more than one foreign key to external models. '
				+ 'Content block models should have only a single foreign key which points to '
				+ "the content's parent.")
		elif len(clinks) == 1: clink_fieldname = clinks[0]
		if not clink_fieldname:
			raise OperationError('Unable to locate a valid foreign key which points to '
				+ "the content's parent")

		return clink_fieldname

	def createContentBlockForm(self, ctype, cmodel):
		''' Create a model form for the content block model
			@input ctype: Content type of the model
			@input cmodel: Content model class
		'''
		clfieldname = self.contentBlockLinkField(cmodel)
		meta = type('Meta', (), { 'model' : cmodel, 'exclude' : [ clfieldname, ] })
		contentblock_modelform = type('ModelForm', (forms.ModelForm, ), {'Meta' : meta })
		return contentblock_modelform

	def clean(self):
		''' Validate page model and content block data
		'''
		# Validate core model data
		cleaned_data = super(ContentBlockArticleForm, self).clean()
		
		# Validate content model data
		contentblock_models = getattr(self._meta.model, 'content_models', {})
		for pcontent in self.pagecontent:
			
			# Content type, model, and form
			ctype = pcontent.get('ctype')
			cmodel = contentblock_models.get(ctype)
			cform = self.contentblock_modelforms.get(ctype)
			if not cmodel or not cform:
				raise forms.ValidationError('This page is not able to save %s content' % ctype)
			
			# Create a copy of the data
			cdata = copy.copy(pcontent)
			
			# Retrieve a copy of content model instance
			if cdata.get('id'):
				try: cobject = cmodel.objects.get(pk=cdata.get('id'))
				except cmodel.DoesNotExist: 
					raise forms.ValidationError(
						'The page content provided %s (id: %s) does not exist' 
							% (ctype, cdata.get('id')))
			else: cobject=None

			# Retrieve name of field which links content and parent model
			try: clfieldname = self.contentBlockLinkField(cmodel)
			except OperationError as err: raise forms.ValidationError(err.message)

			if self.instance: cdata[clfieldname] = self.instance.pk

			# Create form instance/validate data
			cform_instance = cform(cdata, instance=cobject)
			if cform_instance.is_valid():
				# Add validated content form to 
				self.contentblock_validforms[cdata.get('order')] = cform_instance
			else: raise forms.ValidationError('Unable to save content page')

		return cleaned_data

	def save(self, *args, **kwargs):
		'''	Save the model instance and all related content blocks. Both the parent
			model instance and content blocks instances are saved as part of the routine,
			regardless of whether commit=False is passed as an argument. (Passing commit=False
			causes an error to be thrown.)
		'''
		if kwargs.get('commit') == False: raise ValueError('commit=False is an invalid option')

		# Save the parent model instance
		pmodel = super(ContentBlockArticleForm, self).save(*args, **kwargs)
		pmodel.save()
		
		# Track references to content to facilitate backend sync
		pmodel_pagecontent = pmodel.pagecontent_bytype(modelinstance=False)
		contentblock_id = {}
		
		# Save model forms with valid instances attached
		for cmform in filter(lambda cform: cform.instance, self.contentblock_validforms.values()):
			
			clfield = self.contentBlockLinkField(cmform.instance)
			cminstance = cmform.save(commit=False)
			
			# Check that the parent model pk matches the content block link pk
			try: pkmatch = pmodel.pk == getattr(getattr(cminstance, clfield, None), 'pk', None)
			except: pkmatch = False
			finally:
				# If needed, update the content block foreign key link
				if not pkmatch: setattr(cminstance, clfield, pmodel)
			
			# Commit changes to the database
			reportkey = False
			if not cminstance.pk: reportkey = True
			cminstance.save()
			if reportkey: contentblock_id[cminstance.order] = cminstance.pk

			# Remove model instance pk from sync list
			if cminstance.pk in pmodel_pagecontent.get(cminstance.contenttype, []):
				pmodel_pagecontent[cminstance.contenttype].remove(cminstance.pk)

		# Sync client model state with backend state
		contentblock_models = getattr(self._meta.model, 'content_models', {})
		for ctype in pmodel_pagecontent.keys():
			if ctype in contentblock_models.keys():
				contentmodel = contentblock_models.get(ctype)
				for cpk in pmodel_pagecontent.get(ctype):
					# Remove content blocks from backend model
					try:
						cminstance = contentmodel.objects.get(pk=cpk)
						cminstance.delete()
					except cminstance.DoesNotExist: pass

		# Report relevant operation details
		if contentblock_id: self.opdetails['contentblock_id'] = contentblock_id

		return pmodel


class ArticleCoreAdminForm(ArticleForm):
	''' Article validation form appropriate for use with Contently simple content
		models and the Django admin interface

		@property category_model(content.models.SiteCategory child) : 
			A SiteCategory child model to be used for classifying article contents
	'''
	def category_model_inheritance_error(self):
		raise ConfigurationError(
			'The category model should be a child of content.models.SiteCategory', http_code=500)

	@property
	def url_admin_categorysearch(self):
		''' Category search URL for Django admin structures
		'''
		if self.category_model is None:
			raise ConfigurationError('Category model not defined. It should '
				+ 'be added to the model definition as the category_model property',
				http_code=500)
		if not hasattr(self.category_model, 'app_model_labels'):
			self.category_model_inheritance_error()
			
		return reverse('admin:%s-%s-lookup' % self.category_model.app_model_labels)

	@property
	def url_admin_createarticle(self):
		''' REST API url to create new model instances for Django admin structures
		'''
		if not self._meta.model:
			raise ConfigurationError('No model intance has been defined for the form',
				http_code=500)
		if not hasattr(self._meta.model, 'app_model_labels'):
			self.category_model_inheritance_error()
		return reverse('admin:%s-%s-apicreate' % self._meta.model.app_model_labels)

	@property
	def url_admin_model_indexpage(self):
		''' Url for the model's index page
		'''
		return reverse('admin:%s_%s_changelist' % self._meta.model.app_model_labels)


class ArticleAdminForm(ArticleCoreAdminForm):
	'''	Article admin form with pre-defined title field
	'''
	title = forms.CharField(widget=forms.TextInput(
		attrs={'placeholder':'Page Title', 'class' : 'page-title'}))

	class Meta:
		widgets = {
			'published' : guru_widgets.BackboneGuruAdminSwitch,
		}

	


class ContentBlockArticleAdminForm(ContentBlockArticleForm, ArticleAdminForm):
	''' Article validation form appropriate for use with Contently content block
		models and the Django admin interface. Validates and updates content block
		models that have been provided in the content models property.
	'''
	pass


class CodeAdminCoreForm(ArticleCoreAdminForm):
	'''	Admin form appropriate for working with models with markup/programming content fields
	'''

	class Media:
		css = content_widgets.CODE_CSS
		js = content_widgets.CODE_JS

	def __init__(self, *args, **kwargs):
		
		# Retrieve programming language from the model
		if hasattr(self._meta.model, 'code_language'):
			self._code_language = getattr(self._meta.model, 'code_language')
		
		else:
			
			# Retrieve the programming language from the model fields
			markup_fields = model_fields(self._meta.model._meta.fields, MarkupField)
			if markup_fields:
				self._code_language = dict((field.attname, field.markup_type) for field in markup_fields)

		# For models without a code language specified, raise an error (incorrect type of form for model)
		if not self._code_language:
			raise ConfigurationError('Please specify the programming or markup  '
				+ 'language that the code is written in.')
		
		super(CodeAdminCoreForm, self).__init__(*args, **kwargs)

		# Add language property to the widget
		if isinstance(self._code_language, dict):
			for fieldname, code_language in six.iteritems(self._code_language):
				codefield = self.fields.get(fieldname)
				if hasattr(codefield, 'widget'):
					setattr(codefield.widget, 'code_language', code_language)
	
	@property
	def code_language(self):
		'''	Programming or markup language that code data associated with the form is written in
			@returns (str). String containing the type of code. If there are multiple fields,
				the string will be a key=val pair list separated by spaces.
		'''
		if isinstance(self._code_language, six.string_types):
			return self._code_language
		elif isinstance(self._code_language, dict):
			return ' '.join('%s=%s' % (fieldname, language) 
				for fieldname, language in six.iteritems(self._code_language))

	@property
	def code_editor_fieldnames(self):
		'''	Field names of code editor widgets associated with the form
		'''
		return guru_forms.widget_fieldnames(self.fields, content_widgets.CodeEditorCoreWidget,
			prefix=(self.prefix if self.prefix else ''))

	@property
	def code_editor_fields(self):
		'''	Iterable of data bound code editor fields associated with the form
		'''
		for codefield in self.code_editor_fieldnames.split(' '):
			if self.fields.get(codefield):
				yield self[codefield]


class CodeAdminForm(CodeAdminCoreForm):
	'''	Code admin form with predefined title and url_stub properties
	'''
	title = forms.CharField(widget=forms.TextInput(
		attrs={'placeholder' : 'Code Description', 'class' : 'page-title'}))
	url_stub = forms.CharField(label='Shortcode', widget=forms.TextInput(
		attrs={'placeholder' : 'Shortcode'} ))
