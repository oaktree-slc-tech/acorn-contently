from django import forms
from django.conf import settings

from django.contrib.sites.models import Site
from django.core.urlresolvers import reverse

from guru.widgets import AutocompleteSearch

from .widgets import CONTENT_CSS, CONTENT_JS


class CategoryForm(forms.ModelForm):

	class Media:
		css = {
			'all' : (settings.STATIC_URL + 'css/guru-admin.css',)
		}

	title = forms.CharField(widget=forms.TextInput(
		attrs={'placeholder':'Category title'}))
	site = forms.ModelMultipleChoiceField(queryset = Site.objects.all(),
		widget = forms.CheckboxSelectMultiple())
	url_stub = forms.CharField(label="Category URL", widget=forms.TextInput(
		{'placeholder' : 'Category URL Stub'}))


class ArticleForm(forms.ModelForm):
	''' Article validation form appropriate for use with Contently
		simple content models

		@property category_model (content.models.SiteCategory child) : 
			A SiteCategory child model to be used for classifying article content
	'''
	category_model = None

	class Media:
		css = CONTENT_CSS
		js = CONTENT_JS

	@property
	def autocomplete_fieldnames(self):
		''' Space separated list of all autocomplete search fields in the form
		'''
		autocomplete_fieldnames = []
		for fieldname in self.fields.keys():
			field = self.fields.get(fieldname)
			widget = getattr(field, 'widget', None)
			if hasattr(widget, 'widget'):
				if type(getattr(widget, 'widget', None)) == AutocompleteSearch:
					autocomplete_fieldnames.append(fieldname)
		return ' '.join(('category',))


class ArticleAdminForm(ArticleForm):
	''' Article validation form appropriate for use with Contently simple content
		models and the Django admin interface

		@property category_model(content.models.SiteCategory child) : 
			A SiteCategory child model to be used for classifying article contents
	'''

	@property
	def url_admin_categorysearch(self):
		''' Category search URL for Django admin structures
		'''
		if self.category_model is None:
			raise ConfigurationError('Category model not defined. It should '
				+ 'be added to the model definition as the category_model property',
				http_code=500)
		if not hasattr(self.category_model, 'app_model_labels'):
			raise ConfigurationError('The category model should be a child of '
				+ 'content.models.SiteCategory',
				http_code=500)
		return reverse('admin:%s-%s-lookup' % self.category_model.app_model_labels)

	@property
	def url_admin_createarticle(self):
		''' REST API url to create new model instances for Django admin structures
		'''
		if not self._meta.model:
			raise ConfigurationError('No model intance has been defined for the form',
				http_code=500)
		if not hasattr(self._meta.model, 'app_model_labels'):
			raise ConfigurationError('The content model should be a child of '
				+ 'guru.models.GuruModel')
		return reverse('admin:%s-%s-apicreate' % self._meta.model.app_model_labels)

	@property
	def url_admin_model_indexpage(self):
		''' Url for the model's index page
		'''
		return reverse('admin:%s_%s_changelist' % self._meta.model.app_model_labels)