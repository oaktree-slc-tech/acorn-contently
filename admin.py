import json, sys, datetime, content, traceback
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse

from django.db import models
from django.contrib.sites.models import Site
from django.utils.timezone import utc
from django.utils.decorators import classonlymethod
from django.db.models import Q

from django.core.urlresolvers import reverse

from django.views.decorators.cache import never_cache
from django.views.defaults import permission_denied, page_not_found, server_error

from guru.admin import SearchModelAdmin, RestModelAdmin
from guru.admin import parse_request, update_data, operation_results
from guru.errors import OperationError, ConfigurationError

import guru.widgets as guru_widgets

# Model Imports
from .models import SiteCategory, HtmlContentBlock
from .forms import CategoryForm, ArticleAdminForm, ContentBlockArticleAdminForm, CodeAdminForm
from .widgets import RedactorBackboneAdminWidget, CodeEditorBackboneAdminWidget, \
	CONTENT_CSS, CONTENT_JS, CODE_CSS, CODE_JS


# Category Admin - Provides 

class CategoryAdmin(SearchModelAdmin):
	'''	Admin structure which can be used for CMS category CRUD operations.
		Provides support JSON based searching of model records.
	'''

	form = CategoryForm

	list_display = ('title', 'url_stub')
	form = CategoryForm
	fieldsets = (
			(None, {
				'classes' : ('content-main', 'admin_changecategory'),
				'fields' : ('title',  
					('site', 'url_stub'))
			}),
		)

	def objectData(self, category):
		category_data = category.__dict__
		return {
			'id' : category.pk,
			'label' : category_data.get('title', ''),
			'title' : category_data.get('title', ''),
			'description' : category_data.get('description', ''),
		}

	def objectLookupQuery(self, search_terms, omodel=None):
		if not omodel: omodel = self.model
		return self.model.objects.filter(
			Q (description__contains=search_terms.get('term', '')) \
			| Q (title__contains=search_terms.get('term', '')))


# Article Admin Structures

class ArticleAdmin(RestModelAdmin):
	''' Article admin structure appropriate for use with simple content models
		
		@property category_model (content.models.SiteCategory child):
			A SiteCategory model to be used for classifying article contents.
			The model child must be provided for either the form or as part of
			the admin structure.
	'''

	form = ArticleAdminForm
	category_model = None

	formfield_overrides = {
		models.TextField : { 'widget' : RedactorBackboneAdminWidget, },
	}

	change_form_template = 'admin/content/simplehtml.change.html'

	class Media:
		css = CONTENT_CSS
		js = CONTENT_JS

	def __init__(self, *args, **kwargs):
		# Ensure that the form has a category model
		if not getattr(self.form, 'category_model'):
			if not self.category_model:
				raise ConfigurationError('No category model specified for the '
					+ 'article admin form or the admin structure')
			self.form.category_model = self.category_model
		super(ArticleAdmin, self).__init__(*args, **kwargs)

	def has_delete_permission(self, request, obj=None):
		'''	Ensure that user has permissions for deleting content
		'''
		# Ensure that protected content cannot be deleted from Django admin
		if getattr(obj, 'protected', False): return False
		return super(ArticleAdmin, self).has_delete_permission(request, obj)

	def has_change_permission(self, request, obj=None):
		'''	Ensure that the user has permissions for modifying content
		'''
		# Ensure that only admin users can modify protected content from Django admin
		if getattr(obj, 'protected', None):
			if getattr(request.user, 'is_superuser', False): return True
			return False

		return super(ArticleAdmin, self).has_change_permission(request, obj)


class ContentBlockArticleAdmin(ArticleAdmin):
	'''	Article admin structure appropriate for use with content block article models
	'''
	form = ContentBlockArticleAdminForm
	change_form_template = 'admin/content/blockarticle.change.html'

	def __init__(self, *args, **kwargs):
		super(ContentBlockArticleAdmin, self).__init__(*args, **kwargs)
		if not self.model.content_models:
			raise ConfigurationError('Unable to initialize the ContentBlockArticleAdmin. '
				+ 'No content block types provided.')
		if not issubclass(self.form, ContentBlockArticleAdminForm):
			raise ConfigurationError('The validation form for the content block admin should '
				+ 'be a child class of ContentBlockArticleAdminForm')


# Content Admin Inline Models

class ContentBlockAdminInline(admin.StackedInline):

	max_num = 0
	ordering = ('order',)

	@classonlymethod
	def blockmodel(cls, blockmodel):
		'''	Return a modified class with the specified ContentBlock model returned as the
			inline model instance.

			@input blockmodel (ContentBlock model child): ContentBlock model to include as
				the model property of the modified class
		'''
		cls.model = blockmodel
		return cls


class HtmlContentBlockAdminInline(ContentBlockAdminInline):
	'''	Inline admin structure which can be used with HTML content blocks
	'''

	formfield_overrides = {
		models.TextField : {'widget' : RedactorBackboneAdminWidget, },
	}

	template = 'admin/content/includes/html.content.change.html'


# Code Editor Admin

class CodeAdmin(ArticleAdmin):
	'''	Content admin structure structure which can be used with simple text models
	'''

	form = CodeAdminForm

	list_display = ('title', 'url_stub')

	formfield_overrides = {
		models.TextField : { 'widget' : CodeEditorBackboneAdminWidget, },
	}

	change_form_template = 'admin/content/code.change.html'

	def __init__(self, *args, **kwargs):
		RestModelAdmin.__init__(self, *args, **kwargs)