import json, sys, datetime, content, traceback
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse

from django.db import models
from django.contrib.sites.models import Site
from django.utils.timezone import utc
from django.db.models import Q

from django.core.urlresolvers import reverse

from django.views.decorators.cache import never_cache
from django.views.defaults import permission_denied, page_not_found, server_error

from guru.admin import SearchModelAdmin, RestModelAdmin
from guru.admin import parse_request, update_data, operation_results
from guru.errors import OperationError, ConfigurationError

from guru.widgets import AutocompleteSearch
import guru.widgets as guru_widgets
# from guru.widgets import AutocompleteSearch

# Model Imports
# from .models import SiteCategory, SiteContent, SiteImage
from .models import SiteCategory
from .forms import CategoryForm, ArticleAdminForm
# from .models import ContentPreviousVersion as PreviousVersion
from .widgets import RedactorBackboneAdminWidget

CONTENT_CSS = {
	'all' : guru_widgets.MLIGHTBOX_CSS + guru_widgets.MLIGHTBOX_CSS_ADMIN
		+ guru_widgets.ADMIN_BASE_CSS,
	# (
		# settings.STATIC_URL + 'js/mlightbox/css/mlightbox.css',
		# settings.STATIC_URL + 'js/mlightbox/css/mlightbox.animate.css',
		# settings.STATIC_URL + 'js/mlightbox/css/admin.lightbox.css',
		# settings.STATIC_URL + 'css/base/admin.guru.base.css',
	# )
}

CONTENT_JS = guru_widgets.BASE_JS + guru_widgets.BASE_JS_PLUGINS \
	+ guru_widgets.MLIGHTBOX_JS + guru_widgets.NOTY_JS \
	+ guru_widgets.BASE_BACKBONE_JS + guru_widgets.BASE_BACKBONE_JS_ADMIN \
	+ guru_widgets.AUTOCOMPLETE_BACKBONE_JS + guru_widgets.BASE_INIT

# (
	# settings.STATIC_URL + 'js/jquery/jquery-min.js',
	# settings.STATIC_URL + 'js/jquery/underscore-min.js',
	# settings.STATIC_URL + 'js/jquery/backbone-min.js',
	# settings.STATIC_URL + 'js/jquery/jquery-ui.min.js',
	# settings.STATIC_URL + 'js/jquery/jquery.browser.js',
	# settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
	# settings.STATIC_URL + 'js/jquery/guru.ajax-init.js',
	# settings.STATIC_URL + 'js/mlightbox/mlightbox.js',
	# settings.STATIC_URL + 'js/noty/jquery.noty.js',
	# settings.STATIC_URL + 'js/noty/layouts/bottom.js',
	# settings.STATIC_URL + 'js/noty/themes/default.js',
	# settings.STATIC_URL + 'js/base/base.models.js',
	# settings.STATIC_URL + 'js/base/admin.base.models.js',
	# settings.STATIC_URL + 'js/base/admin.base.views.js',
	# settings.STATIC_URL + 'js/base/autocomplete.search.views.js',
	# settings.STATIC_URL + 'js/base/admin.base.js',
# )


# class PreviousVersionInline(admin.TabularInline):
#    model = PreviousVersion


# class CategoryForm(forms.ModelForm):

#     # class Meta:
#     #    model = SiteCategory

#     class Media:
#         css = {
#             'all' : (settings.STATIC_URL + 'css/guru-admin.css',)
#         }

#     title = forms.CharField(widget=forms.TextInput(
#         attrs={'placeholder':'Category title'}))
#     site = forms.ModelMultipleChoiceField(queryset = Site.objects.all(),
#         widget = forms.CheckboxSelectMultiple())
#     url_stub = forms.CharField(label="Category URL", widget=forms.TextInput(
#         {'placeholder' : 'Category URL Stub'}))


# class ContentForm(forms.ModelForm):

	# class Media:
	#     css = {
	#         'all' : (settings.STATIC_URL + 'css/guru-admin.css',)
	#     }

	# # class Meta:
	# #    model = SiteContent

	# title = forms.CharField(widget=forms.TextInput(
	#     attrs={'placeholder':'Article title', 'class' : 'changecontent'}))
	# content_abstract = forms.CharField(label="Summary", 
	#     widget=forms.Textarea(
	#         attrs={'rows':'4', 'cols':'50', 'class' : 'changecontent'}), 
	#     required=False)
	# content = forms.CharField(widget=RedactorWidget)
	# # category = forms.ModelMultipleChoiceField(queryset = SiteCategory.objects.all(),
	# #    widget = forms.CheckboxSelectMultiple(attrs = {'class' : 'changecontent'}))
	# url_stub = forms.CharField(label="Article URL", widget=forms.TextInput(
	#     attrs = {'class' : 'changecontent', 'placeholder' : 'Article URL Stub'}))



class CategoryAdmin(SearchModelAdmin):
	list_display = ('title', 'description', 'url_stub')
	form = CategoryForm
	fieldsets = (
			(None, {
				'classes' : ('content-main', 'admin_changecategory'),
				'fields' : ('title', 'description', 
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


# class ArticleAdminForm(forms.ModelForm):
	
#     category_model = SiteCategory

#     @property
#     def url_admin_categorysearch(self):
#         ''' Category search URL for Django admin structures
#         '''
#         if self.category_model is None:
#             raise ConfigurationError('Category model not defined. It should '
#                 + 'be added to the model definition as the category_model property',
#                 http_code=500)/
#         return reverse('admin:%s-%s-lookup' % self.category_model.app_model_labels)

#     @property
#     def url_admin_createarticle(self):
#         ''' REST API url to create new model instances for Django admin structures
#         '''
#         if not self.model:
#             raise ConfigurationError('No model intance has been defined for the form',
#                 http_code=500)
#         if not hasattr(self.model, 'app_model_labels'):
#             raise ConfigurationError('The content model should be a child of '
#                 + 'guru.models.GuruModel')
#         return reverse('admin:%s-%s-apicreate' % self.model.app_model_labels)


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
		models.TextField : {'widget' : RedactorBackboneAdminWidget, },
	}

	class Media:
		css = CONTENT_CSS
		js = CONTENT_JS

	def __init__(self, *args, **kwargs):
		if not getattr(self.form, 'category_model'):
			if not self.category_model:
				raise ConfigurationError('No category model specified for the '
					+ 'article admin form or the admin structure')
			self.form.category_model = self.category_model
		super(ArticleAdmin, self).__init__(*args, **kwargs)

	# @property
	# def url_updatearticle(self):
	#    return reverse('admin:%s-%s-apiupdate', self.app_model_labels)

	# def createNewObject(self):
	#    article = self.model(title='Untitled Article')
	#    article.save()
	#    return article

	# def categoryManagmenetUrls(self):
	#    return patterns('',
	#        url(r'^(?P<articleid>.+)/category/$', 
	#            self.admin_site.admin_view(never_cache(self.updateContentCategory)),
	#            name='%s-%s-category' % self.app_model_labels),
	#    )

	# def assignCategory(self, article, categoryid, remove=False):
	#    '''Assign a category to an article'''
		
	#    ocategory = self.form.category_model.objects.get(pk=categoryid)
	#    if remove: article.category.remove(ocategory)
	#    else: article.category.add(ocategory)

	#    article.save()

	# def updateContentCategory(self, request, articleid, response={}):

	#    try: article = self.model.objects.get(pk=articleid)
	#    except self.model.DoesNotExist: return page_not_found(request)

	#    if request.method == 'POST':

	#        def api_method():

	#            cdata = parse_request(request.body)
	#            if cdata.get('update'):
	#                self.assignCategory(article, cdata.get('id'))
	#                response['operation'] = 'assign-category-%s' % self.model_label
	#            elif cdata.get('remove'):
	#                self.assignCategory(article, cdata.get('id'), remove=True)
	#                response['operation'] = 'remove-category-%s' % self.model_label
	#            else:
	#                raise OperationError('Invalid operation',
	#                    error_code='invalid-operation',
	#                    http_code=400)

	#            return operation_results(response, 'success')

	#        return self.restApiMethod(api_method, response)

	#    return bad_request(request)

	# def get_urls(self):
	#    urls = super(ArticleAdmin, self).get_urls()
	#    contentcategory_urls = self.categoryManagmenetUrls()
	#    return contentcategory_urls + urls


class ContentBlockArticleAdmin(ArticleAdmin):

	ctypes = {}

	# def contentBlockRestUrls(self):
	#    return patterns('',
	#        url(r'^(?P<articleid>.+)/content/update/$', 
	#            self.admin_site.admin_view(never_cache(self.updateContentBlock)),
	#            name='%s-%s-content' % self.app_model_labels),
	#    )

	# def instanceApiUrls(self, model_admin, article):
	#    return {
	#        'content-href' : reverse('admin:%s-%s-content' % self.app_model_labels, args=(article.pk,)),
	#        'category-href' : reverse('admin:%s-%s-category' % self.app_model_labels, args=(article.pk,))
	#    }

	# def updateContentBlock(self, request, articleid, response={}):
	#    # Retrieve article reference from database
	#    try: article = self.model.objects.get(pk=articleid)
	#    except self.model.DoesNotExist: return page_not_found(request)

	#    if request.method == 'POST':

	#        def api_method():

				# Parse request body
	#            cdata = parse_request(request.body)
	#            if not cdata.get('content-type') in self.ctypes:
	#                raise OperationError('Invalid content type',
	#                    error_code='invalid-content-type',
	#                    user_message='Invalid content type',
	#                    http_code=409)

	#            objectmodel = self.ctypes.get(cdata.get('content-type'))

	#            if cdata.get('remove') or cdata.get('update'):
	#                try: cobject = objectmodel.objects.get(pk=cdata.get('id'))
	#                except objectmodel.DoesNotExist: return page_not_found(request)
				
				# Create content block
	#            elif cdata.get('create'):
	#                cobject = objectmodel(article=article)
	#                cobject.save()
	#                response['pk'] = cobject.pk
	#                response['operation'] = 'create-content-block'

				# Update content properties
	#            if cdata.get('update') or cdata.get('create'):
	#                return update_data(cdata, cobject, response=response)
				
				# Remove content block
	#            elif cdata.get('remove'):
	#                cobject.delete()
	#                response['operation'] = 'delete-content-block'
	#                return operation_results(response, 'success')

	#        try: return self.restApiMethod(api_method, response)
	#        except: print traceback.print_exc()

	#    return bad_request(request)

	# def get_urls(self):
	#    urls = super(ContentBlockArticleAdmin, self).get_urls()
	#    contentblock_urls = self.contentBlockRestUrls()
	#    return contentblock_urls + urls


# class ContentAdmin(admin.ModelAdmin):
#     date_hierarchy = 'created'
#     fieldsets = (
#             ('Article Text', {
#                 'classes' : ('content-main', 'admin_changecontent'),
#                 'fields' : ('title', 'content', )
#             }),
#             ('Website Options', {
#                 'classes' : ('sidebar', 'data-supplemental', 'admin_changecontent'),
#                 'fields' : ('category', 'content_abstract',  'url_stub', ),
#             }),
#         )
#     search_fields = ('title','content','url_stub')
#     form = ContentForm
#     list_display = ( 'title','content_abstract', 'url_stub')
#     list_filter = ('category',)

#     def get_urls(self):
#         urls = super(ContentAdmin, self).get_urls()
#         ajax_urls = patterns('',
#             (r'^(?P<pk>.+)/ajax/$', self.admin_site.admin_view(self.ajaxRequest)),
#         )
#         return ajax_urls + urls

	# def ajaxRequest(self, request, pk=None):
	#     response = {}

	#     # Process posted data
	#     if request.method == 'POST':
	#         # Parse model and determine whether the submitted data is valid
	#         if pk != 'add':
	#             content_record = SiteContent.objects.get(pk=pk)
	#         else: content_record = None
	#         content_ = ContentForm(data=request.POST, instance=content_record)
	#         response['content-valid'] = content_.is_valid()
			
	#         # Save content to database
	#         if response['content-valid']:
	#             content_.save()
	#             response['update-status'] = 'successful'
				
	#             # Check for a new previous version
	#             if pk != 'add':
	#                 try:
	#                     latest_pversion = PreviousVersion.objects \
	#                         .filter(entry=pk).latest('created')
	#                     if content.utcNow() - latest_pversion.created \
	#                         < datetime.timedelta(seconds=0.5):
	#                         response['pversion'] = {
	#                             'id' : latest_pversion.pk,
	#                             'modified' : latest_pversion.modified.isoformat(),
	#                         }
	#                 except PreviousVersion.DoesNotExist: pass

	#         # Content failed validation
	#         else:
	#             response['form-errors'] = content_.errors
	#             response['result'] = 'failed'
		
	#     # Invalid request
	#     else: response['error'] = 'Inavlid request'
		
	#     return HttpResponse(json.dumps(response))


# admin.site.register(SiteCategory, CategoryAdmin)
# admin.site.register(SiteContent, ContentAdmin)
# admin.site.register(SiteImage)