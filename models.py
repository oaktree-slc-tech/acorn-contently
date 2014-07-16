import os, sys, datetime, StringIO, mimetypes, tempfile, content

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

# Tree Traversal
from mptt.models import MPTTModel, TreeForeignKey

from PIL import Image

IMAGE_ENCODING_TYPES = {
	'JPG' : 'JPEG',
	'JPEG' : 'JPEG',
	'PNG' : 'PNG',
	'TIF' : 'TIFF',
	'TIFF' : 'TIFF',
}


# def update_model_data(cobject, field, value):
#	'''Update the model data with the provided value'''

	# Verify that the field is in the model, update value
#	if field in cobject.__dict__.keys():
#		cobject.__dict__[field] = value
#	else:
#		raise OperationError('Unable to update model property',
#			error_code='invalid-attribute',
#			user_message='Unable to update the model property. '
#				+ 'Field %s does not exist' % str(field),
#			http_code=409)


# def resizeImage(image_, size_):
#	'''Resize the provided image while maintaining aspect ratio'''
	
	# Create PIL size object
#	size = size_, size_

	# Retrieve extension and mimetype of the file
#	try:
#		image_ext = os.path.splitext(image_.name)[1].lstrip('.').upper()
#		assert image_ext in IMAGE_ENCODING_TYPES
#		mimetype_ = mimetypes.guess_type(image_.name)
#		if mimetype_ is not None: image_type = mimetype_[0]
#	except: raise IOError('Image type is not supported')

	# Create tempfile to perform resize
#	try: 
#		tmp = tempfile.NamedTemporaryFile(delete=False)
#		for line_ in image_:
#			tmp.write(line_)
#		tmp.close()
#	except: raise IOError('Unable to create temp file')
	
	# Generate thumbnail
#	try:
#		img = Image.open(tmp.name)
#		img.thumbnail(size, Image.ANTIALIAS)
#	except: raise IOError('Unable to resize image')

	# Return resized image as a JPEG
#	try:
#		rstring = StringIO.StringIO()
#		img.save(rstring, IMAGE_ENCODING_TYPES[image_ext])
#		rfile = InMemoryUploadedFile(
#			rstring, None, image_.name, image_type, rstring.len, None)
#	except: raise IOError('Unable to write image to disk')

	# Delete temp file
#	try: os.remove(tmp.name)
#	except: raise IOError('Unable to delete temp file')

#	return rfile

PUBLISHED_DRAFT = (
	(True, 'Published'),
	(False, 'Draft'),
)


# Content Base Models

class ContentType(GuruModel):
	'''	Base model used for HTML site content (abstract model)
	'''

	title = models.CharField('Title', max_length=512)
	url_stub = models.CharField('Shortcode', 
		max_length=128, null=True, blank=True)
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

	@property
	def url_admin_apiupdate(self):
		return reverse('admin:%s-%s-apiupdate' % self.app_model_labels, args=(self.pk, ))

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


class SimpleHtmlContent(MPTTModel, ContentType):
	''' Content model which can be used for simple HTML content
	'''
	content = models.TextField('Content', null=True, blank=True)
	parent = TreeForeignKey('self', null=True, blank=True, related_name='children')

	# Field types
	datetime_fields = ('created', 'modified')
	boolean_fields = ('published',)

	class Meta: 
		abstract = True
		unique_together = ('parent', 'url_stub')


class SitePage(MPTTModel, ContentType):
	''' Content model which can link to multiple types of content including HTML, images, 
		videos, and others. Linked content should inherit from the ContentBlock type 
		(abstract model).

		@property content_models (dictionary of content models indexed to content type):
			A dictionary of content models to be used in the page indexed to the content type.
			Example:

				content_models = { 'html' : HtmlContentBlock, 'image' : ImageContentBlock }
	'''

	parent = TreeForeignKey('self', null=True, blank=True, related_name='children')
	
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

	contenttype = 'html'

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


# class SiteContent(ContentType):
#	'''Model used for HTML site content'''

#	content_abstract = models.TextField('Summary',  null=True, blank=True)
#	content = models.TextField('Content',  null=True, blank=True)
#	category = models.ManyToManyField(SiteCategory)

#	class Meta:
#		verbose_name = 'HTML'
#		verbose_name_plural = 'Pages and Articles'

#	def __unicode__(self):
#		s_ = [self.title]
#		return ' : '.join(s_)

#	def save(self, *args, **kwargs):
#		'''Save a copy of the content'''

		# Check to see if the content is in the database,
		# if so, save the previous draft into the history
#		try:
			# Retrieve database version
#			db_version = SiteContent.objects.get(pk=self.pk)
			# Check to see if there are any changes
#			if (db_version.content != self.content):
#				old_version = PreviousVersion(entry=self,
#					content=db_version.content,
#					modified=self.modified,
#					created=content.utcNow())
#				old_version.save()
#		except: pass
#		self.modified = content.utcNow()
#		super(SiteContent, self).save(*args, **kwargs)


# class SiteImage(models.Model):
# 	'''Model used for image content'''

# 	title = models.CharField(max_length=512)
# 	alt_text = models.CharField(max_length=256, null=True, blank=True)
# 	imagefile = models.ImageField(upload_to='images/original/%Y/%m/%d/')
# 	thumbnail = models.ImageField(upload_to='images/thumb/%Y/%m/%d/', 
# 		null=True, blank=True, editable=False)
# 	htmlimage = models.ImageField(upload_to='images/html/%Y/%m/%d/', 
# 		null=True, blank=True, editable=False)
# 	created = models.DateTimeField(editable=False)

# 	class Meta:
# 		verbose_name = 'Image'
# 		verbose_name_plural = 'Images'

# 	def __unicode__(self):
# 		s_ = [self.title,]
# 		if self.alt_text: s_.append(self.alt_text)
# 		return ' : '.join(s_)

# 	def save(self, *args, **kwargs):
# 		'''Create an image thumbnail and an image sized to the layout
# 			of the website. Commit changes to the database.'''

# 		create_smallimages = False

# 		# Check to see if the user is updating content
# 		if self.pk is not None:
# 			orig = SiteImage.objects.get(pk=self.pk)
# 			# Check to see if the image file changed
# 			if orig.imagefile != self.imagefile:
# 				orig.deleteImageFiles()
# 				create_smallimages = True
		
# 		# New record in database
# 		elif self.pk is None: create_smallimages = True

# 		# Create thumbnail and html images
# 		if create_smallimages:
# 			self.htmlimage = resizeImage(self.imagefile, settings.IMAGE_SIZES['article'])
# 			self.thumbnail = resizeImage(self.htmlimage, settings.IMAGE_SIZES['thumbnail'])
		
# 		# Add time the image was uploaded
# 		if not self.created:
# 			self.created = content.utcNow()
# 		super(SiteImage, self).save(*args, **kwargs)

# 	def deleteImageFiles(self, imagefiles=None):
# 		'''Delete image files thare associated with the model. By default, it will
# 			delete all of the image files. It is possible to over-ride this behavior
# 			by providing a list of the imagefields that you would like to delete.'''

# 		if not imagefiles:
# 			imagefiles = [self.imagefile, self.thumbnail, self.htmlimage]

# 		for imagefile_ in imagefiles:
# 			try: imagefile_.storage.delete(imagefile_.path)
# 			except: IOError('Unable to delete imagefile')

# @receiver(post_delete, sender=SiteImage)
# def deleteImages_postDelete(sender, instance, using, **kwargs):
# 	instance.deleteImageFiles()


class PreviousVersion(models.Model):
	content = models.TextField('Content', null=True, blank=True)
	modified = models.DateTimeField('Date Modified', null=True, blank=True)
	created = models.DateTimeField('Date Previous Version Created', 
		null=True, blank=True)

	class Meta:
		abstract = True


# class ContentPreviousVersion(models.Model):
#	'''Model used to store previous version of HTML site content'''

#	entry = models.ForeignKey(SiteContent, related_name='previous_versions')

#	def __unicode__(self):
#		return ' : '.join(
#			(self.entry.title, datetime.datetime.strftime(self.modified, '%Y/%m/%d')))