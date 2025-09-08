# Oak-Tree Contently
Oak-Tree content base application which contains models, views, helper functions and JavaScript to help in the creation of content models for Oak-Tree sites. Content models defined from Contently components are intended to be simple without complex version history or editor dependencies. For a full CMS capable of complex layouts and customizability, use [Wagtail CMS](https://wagtail.org/) and [Wagtail Content Handlers](https://code.oak-tree.tech/django-apps/wagtail-content).

Features:

* models for creating simple HTML, markup, or programmatic content in a uniform way
* HTML editor based on Redactor which can be used for editing simple HTML content
* code editor based on ACE for editing programmatic or markup based content



## Quickstart
Contently database fields and editors are most commonly used as part of a Django admin based editor. This entails:

1. Creating a model field using `MarkupField`  on a model.
2. Creating a custom model form for the model field which provides a `CodeEditorAdminWidget` override.
3. Creating a Django Admin structure which uses the model form.

The example below, which is used with the [Sonador Project](https://sonador.oak-tree.tech) to allow for the creation of a "Welcome Message" which can be unique to specific Sites provided by the same Sonador deployment shows how these three components are created and registered with Django.

**1: Create `MarkupField`**. The code in the listing below should be added to `models.py` (or to a `models` submodule).

```python
from django.db import models
from django.contrib.sites.models import Site

from content.db import MarkupField


class SonadorSite(Site):
	''' Subclass model for Site which provides a logo field
	'''
	logo = models.FileField(upload_to='sites/branding', null=True, blank=True)
	favicon = models.FileField(upload_to='sites/branding/favicon', null=True, blank=True)

	welcome = MarkupField(verbose_name='Welcome Message', markup_type='markdown', null=True, blank=True,
		help_text='Message displayed to new users who have not yet been granted to access to data or resources.')

	class Meta:
		app_label = 'sites'
		verbose_name = 'Site'
		verbose_name_plural = 'Sites'
```

Notes: 
* The code in the listing above subclasses the Django [`Site`](https://docs.djangoproject.com/en/5.2/ref/contrib/sites/) model and provides three custom fields to help facilitate branding/white-labelling in Sonador. `welcome` is a custom message, written in Markdown, that allows for a unique message for a site within Sonador.
* `MarkupField` is provided by Contently and provides the attributes needed to render an editor for Markdown content.

**2: Create Custom Model Form** and **3: Create Django Admin**. The code in the listing below should be added an `admin.py` (or admin submodule).

```python
from django import forms
from django.contrib import admin

from content.widgets import CodeEditorAdminWidget


# Site Management


class SonadorSiteAdminForm(forms.ModelForm):
	'''	ModelAdmin form which provides an ACE text editor for the site "Welcome" message.
	'''
	class Meta:
		model = SonadorSite
		fields = '__all__'
		widgets = { 'welcome': CodeEditorAdminWidget(code_language='markdown'), }

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)

		self.fields['welcome'].widget.attrs.update({ CodeEditorAdminWidget.code_language_attr: 'markdown' })


@admin.register(SonadorSite)
class SonadorSitesAdmin(admin.ModelAdmin):
	'''	Model admin instance for managing Sonador site instances	
	'''
	list_display = ('id', 'name', 'domain')

	fieldsets = (
		('Site Properties', { 'fields': ('name', 'domain')}),
		('Site Branding', { 'fields': ('logo', 'favicon', 'welcome')})
	)

	form = SonadorSiteAdminForm
```

Notes:
* `CodeEditorAdminWidget` is designed to work with Django forms and admin sites. Contently also includes more advanced editor that can be used within Django Admin based Backbone.js applications. For most applications, `CodeEditorAdminWidget` should be used.
* `CodeEditorAdminWidget` provides an ACE editor which supports content highlighting and advanced editing capabilities for Markdown, Python, JavaScript, YAML, and many other languages. This attribute is set within Contently via the `code_language` attribute.


## Dependencies
When integrated into a web project, Contently requires the following Oak-Tree libraries be present inside the project's `lib` folder:

* `lib/guru`: base project with foundation model, view, and form components that extend Django to work with frontend frameworks and provide the building blocks for sites that follow Oak-Tree conventions
* `lib/secure`: secure/encypted fields and methods which make it easy to build JSON over REST API endpoints



## JavaScript Processing Tasks
If you plan on using the ACE code editor components of Contently, JavaScript pre-processing is required. A task needs to be created to concatenate, minify, and copy the ACE JavaScript and CSS assets from the `jslib` folder to an appropriate location in the `static` tree. By convention, this type of JavaScript processing is done using GulpJS and tasks are defined in the root of a project. For task requirements and a sample GulpJS task, please see the Contently documentation (available in the `docs` folder).