import os, sys, datetime, mimetypes, tempfile, content
from six.moves import StringIO

from itertools import chain

from django.conf import settings
from django.db import models
from django.utils.timezone import utc
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.contrib.sites.models import Site

from django.dispatch import receiver
from django.db.models.signals import post_delete

from django.core.urlresolvers import reverse

from guru.models import GuruModel
from guru.helpers import convert2int
from guru.errors import OperationError, ConfigurationError

from PIL import Image

from . import apisettings as contentapi

IMAGE_ENCODING_TYPES = {
	'JPG' : 'JPEG',
	'JPEG' : 'JPEG',
	'PNG' : 'PNG',
	'TIF' : 'TIFF',
	'TIFF' : 'TIFF',
}

PUBLISHED_DRAFT = (
	(True, 'Published'),
	(False, 'Draft'),
)


# Content Base Models


class ContentTypeMixin(object):
	'''	Mixin object which provides properties required by Contently views,
		admin structures, and helper methods
	'''
	@property
	def url_admin_apiupdate(self):
		return reverse('admin:%s-%s-apiupdate' % self.app_model_labels, args=(self.pk, ))


class ContentType(ContentTypeMixin, GuruModel):
	'''	Base model used for HTML site content (abstract model)
	'''
	title = models.CharField('Title', max_length=512)
	url_stub = models.CharField('Shortcode', max_length=128, null=True)
	created = models.DateTimeField('Date Created',
		auto_now_add=True, null=True, blank=True, editable=False)
	modified = models.DateTimeField('Date Modified', 
		null=True, blank=True, editable=False)
	published = models.BooleanField('Published/Draft', default=False, choices=PUBLISHED_DRAFT)

	class Meta:
		abstract = True

	def save(self, *args, **kwargs):
		'''Save entry and a created timestamp'''
		if not self.created: self.created = content.utcNow()
		self.modified = content.utcNow()
		if not self.url_stub: self.url_stub = self.urlstub
		super(ContentType, self).save(*args, **kwargs)

	@property
	def urlstub(self):
		return self.url_stub if self.url_stub is not None \
			else self.title.lower().strip('''!@#$%^&*'"()[];:<>,?+''').replace(' ', '-')

	def __unicode__(self): return ' : '.join((self.title,))


class SimpleTextContent(ContentType):
	'''	Content model which can be used for text based content. This includes
		text based markup (such as markdown, textile, or LaTeX)

		@property code_langage (string, optional):
			When the SimpleTextContent model is used for programming or markup
			languages, this field should be used to specify which language the 
			code is written in (i.e., 'html', 'javascript', 'python').
	'''

	content = models.TextField('Content', null=True, blank=True)

	class Meta:
		abstract = True


class SimpleHtmlContent(ContentType):
	''' Content model which can be used for simple HTML content
	'''
	content = models.TextField('Content', null=True, blank=True)

	# Field types
	datetime_fields = ('created', 'modified')
	boolean_fields = ('published',)

	class Meta: 
		abstract = True
		unique_together = ('parent', 'url_stub')


class SitePage(ContentType):
	''' Content model which can link to multiple types of content including HTML, images, 
		videos, and others. Linked content should inherit from the ContentBlock type 
		(abstract model).

		@property content_models (dictionary of content models indexed to content type):
			A dictionary of content models to be used in the page indexed to the content type.
			Example:

				content_models = { 'html' : HtmlContentBlock, 'image' : ImageContentBlock }
	'''
	
	content_models = {}

	class Meta:
		abstract = True
		unique_together = ('parent', 'url_stub')

	def __init__(self, *args, **kwargs):
		if not self.content_models:
			raise OperationError('Content models have been defined. Please add a dictionary of '
				+ 'valid ContentBlock models to the page content_models property indexed '
				+ 'to their content type tag')
		super(SitePage, self).__init__(*args, **kwargs)

	def pagecontent_bytype(self, modelinstance=True):
		'''	Return a dictionary of all content blocks associated with the model, indexed
			by content type. Example:

				{ 'html' : [model1, model2, model3, ... ], 'image' : [image1, image2, ... ] }

			@input modelinstance (default=True): Return full model instances.
				When set to false, only the primary keys of the model are returned.
		'''
		mcontent = {}
		for ctype in self.content_models.keys():
			contentmodel = self.content_models.get(ctype)
			if modelinstance: mcontent[ctype] = contentmodel.objects.filter(article=self)
			else: mcontent[ctype] = [cmodel.pk for cmodel in contentmodel.objects.filter(article=self)]
		return mcontent

	@property
	def pagecontent(self):
		pcontent = []
		for contentblock in self.pagecontent_bytype().values():
			pcontent.extend(contentblock)
		return sorted(pcontent, key=lambda block: block.order)



# Content Block Base Models

class ContentBlock(GuruModel):
	''' Base class which can be used to create blocks of HTML content (abstract model).
		
		@dataproperty order (PositiveInteger): Order that the content block should appear in
		@dataproperty content (Text): Content of the block. Should be stored as text.

		@property template: Path to the template which should be used to render the content block.
			All ContentBlocks should provide a template which describes how the block should be
			rendered.
	'''
	order = models.PositiveIntegerField(help_text='Order of the content', default=0);
	content = models.TextField('Content', null=True, blank=True)

	contenttype = None
	template = None

	class Meta:
		abstract = True
		ordering = ('order',)

	def __init__(self, *args, **kwargs):
		if not self.contenttype:
			raise ConfigurationError('No content type tag has been specified '
				+ 'for the content block')
		if not self.template:
			raise ConfigurationError('No template has been specified for the content block')
		super(ContentBlock, self).__init__(*args, **kwargs)


class HtmlContentBlock(ContentBlock):

	template = 'contentblocks/html.content.html'

	contenttype = contentapi.API_CONTENT_TYPE_HTML

	class Meta:
		abstract = True 


# Site Category - Base Models

class SiteCategory(ContentType):
	''' Base class which can be used to create site categories (abstract model).

		@dataproperty description (Char): Category description (maximum length=512 characters)
		@dataproperty site (External key): Sites which are able to access the content
	'''

	description = models.CharField(max_length=512)
	site = models.ManyToManyField(Site)

	class Meta:
		abstract = True
		verbose_name = 'Category'
		verbose_name_plural = 'Web Site Categories'

	def __unicode__(self, extended=False):
		details = (self.title, )
		if extended: details = (self.title, self.description)
		return ' : '.join([unicode(s) for s in details if s is not None])


class PreviousVersion(models.Model):
	content = models.TextField('Content', null=True, blank=True)
	modified = models.DateTimeField('Date Modified', null=True, blank=True)
	created = models.DateTimeField('Date Previous Version Created', 
		null=True, blank=True)

	class Meta:
		abstract = True
