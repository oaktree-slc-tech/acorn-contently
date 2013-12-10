import json, sys, datetime, content, traceback
from django.conf import settings
from django import forms
from django.contrib import admin
from django.conf.urls import patterns, include, url
from django.http import HttpResponse

from django.contrib.sites.models import Site
from django.utils.timezone import utc
from django.db.models import Q

from django.core.urlresolvers import reverse

from django.views.decorators.cache import never_cache
from django.views.defaults import permission_denied, page_not_found, server_error

from guru.admin import SearchModelAdmin, RestModelAdmin
from guru.admin import parse_request, update_data, operation_results

# Model Imports
# from .models import SiteCategory, SiteContent, SiteImage
from .models import SiteCategory, SiteImage
# from .models import ContentPreviousVersion as PreviousVersion
from .widgets import AutocompleteSearch


# class PreviousVersionInline(admin.TabularInline):
#    model = PreviousVersion


class RedactorWidget(forms.Textarea):

    classtag = 'redactor-edit'

    class Media :

        js = ( 
                settings.STATIC_URL + 'js/jquery/jquery-1.9.min.js',
                settings.STATIC_URL + 'js/jquery/underscore-1.4.min.js',
                settings.STATIC_URL + 'js/jquery/backbone-1.0.min.js',
                settings.STATIC_URL + 'js/jquery/jquery.cookie.js',
                settings.STATIC_URL + 'js/guru.ajax-init.js',
                settings.STATIC_URL + 'js/redactor/redactor.js',
                settings.STATIC_URL + 'js/cms.base.js',
                settings.STATIC_URL + 'js/cms.category.js',
                settings.STATIC_URL + 'js/content.editor.js',
            )
        css = {
            'all' : (
                    settings.STATIC_URL + 'js/redactor/redactor.css',
                    settings.STATIC_URL + 'js/redactor/redactor.extra.css',
                    settings.STATIC_URL + 'css/mlightbox.css',
                ),
            }

    def __init__(self, *args, **kwargs):

        # Add redactor-edit to the class list
        if kwargs.get('attrs'):
            if kwargs.get('attrs').get('class'):
                pclass = kwargs.get('attrs').get('class')
            else: pclass = ''
            classlist = ' '.join(pclass, self.classtag)
        else:
            kwargs['attrs'] = {}
            classlist = self.classtag
        kwargs['attrs']['class'] = classlist

        # Initialize the widget
        super(forms.Textarea, self).__init__(*args, **kwargs)


class CategoryForm(forms.ModelForm):

    class Meta:
        model = SiteCategory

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


class ArticleAdminForm(forms.ModelForm):
    category_model = SiteCategory

    @property
    def searchurl(self):
        if self.category_model is None:
            raise OperationError('Category model not defined',
                error_code='category-model-undefined',
                http_code=500)

        return reverse('admin:%s-%s-lookup' 
            % (self.category_model._meta.app_label.lower(), self.category_model._meta.object_name.lower()))


class ArticleAdmin(RestModelAdmin):

    def createNewObject(self):
        article = self.model(title='Untitled Article')
        article.save()
        return article

    def categoryManagmenetUrls(self):
        return patterns('',
            url(r'^(?P<articleid>.+)/category/$', 
                self.admin_site.admin_view(never_cache(self.updateContentCategory)),
                name='%s-%s-category' % self.app_model_labels),
        )

    def assignCategory(self, article, categoryid, remove=False):
        '''Assign a category to an article'''
        
        ocategory = self.form.category_model.objects.get(pk=categoryid)
        if remove: article.category.remove(ocategory)
        else: article.category.add(ocategory)

        article.save()

    def updateContentCategory(self, request, articleid, response={}):

        try: article = self.model.objects.get(pk=articleid)
        except self.model.DoesNotExist: return page_not_found(request)

        if request.method == 'POST':

            def api_method():

                cdata = parse_request(request.body)
                if cdata.get('update'):
                    self.assignCategory(article, cdata.get('id'))
                    response['operation'] = 'assign-category-%s' % self.model_label
                elif cdata.get('remove'):
                    self.assignCategory(article, cdata.get('id'), remove=True)
                    response['operation'] = 'remove-category-%s' % self.model_label
                else:
                    raise OperationError('Invalid operation',
                        error_code='invalid-operation',
                        http_code=400)

                return operation_results(response, 'success')

            return self.restApiMethod(api_method, response)

        return bad_request(request)

    def get_urls(self):
        urls = super(ArticleAdmin, self).get_urls()
        contentcategory_urls = self.categoryManagmenetUrls()
        return contentcategory_urls + urls


class ContentBlockArticleAdmin(ArticleAdmin):

    ctypes = {}

    def contentBlockRestUrls(self):
        return patterns('',
            url(r'^(?P<articleid>.+)/content/update/$', 
                self.admin_site.admin_view(never_cache(self.updateContentBlock)),
                name='%s-%s-content' % self.app_model_labels),
        )

    def instanceApiUrls(self, model_admin, article):
        return {
            'content-href' : reverse('admin:%s-%s-content' % self.app_model_labels, args=(article.pk,)),
            'category-href' : reverse('admin:%s-%s-category' % self.app_model_labels, args=(article.pk,))
        }

    def updateContentBlock(self, request, articleid, response={}):
        # Retrieve article reference from database
        try: article = self.model.objects.get(pk=articleid)
        except self.model.DoesNotExist: return page_not_found(request)

        if request.method == 'POST':

            def api_method():

                # Parse request body
                cdata = parse_request(request.body)
                if not cdata.get('content-type') in self.ctypes:
                    raise OperationError('Invalid content type',
                        error_code='invalid-content-type',
                        user_message='Invalid content type',
                        http_code=409)

                objectmodel = self.ctypes.get(cdata.get('content-type'))

                if cdata.get('remove') or cdata.get('update'):
                    try: cobject = objectmodel.objects.get(pk=cdata.get('id'))
                    except objectmodel.DoesNotExist: return page_not_found(request)
                
                # Create content block
                elif cdata.get('create'):
                    cobject = objectmodel(article=article)
                    cobject.save()
                    response['pk'] = cobject.pk
                    response['operation'] = 'create-content-block'

                # Update content properties
                if cdata.get('update') or cdata.get('create'):
                    return update_data(cdata, cobject, response=response)
                
                # Remove content block
                elif cdata.get('remove'):
                    cobject.delete()
                    response['operation'] = 'delete-content-block'
                    return operation_results(response, 'success')

            try: return self.restApiMethod(api_method, response)
            except: print traceback.print_exc()

        return bad_request(request)

    def get_urls(self):
        urls = super(ContentBlockArticleAdmin, self).get_urls()
        contentblock_urls = self.contentBlockRestUrls()
        return contentblock_urls + urls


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
admin.site.register(SiteImage)