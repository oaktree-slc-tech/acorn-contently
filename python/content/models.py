import os, sys, datetime, StringIO, \
	mimetypes, tempfile
from django.conf import settings
from django.db import models
from django.utils.timezone import utc
from django.core.files.uploadedfile import InMemoryUploadedFile

from django.dispatch import receiver
from django.db.models.signals import post_delete

from PIL import Image

IMAGE_ENCODING_TYPES = {
	'JPG' : 'JPEG',
	'JPEG' : 'JPEG',
	'PNG' : 'PNG',
	'TIF' : 'TIFF',
	'TIFF' : 'TIFF',
}


def resizeImage(image_, size_):
	'''Resize the provided image while maintaining aspect ratio'''
	
	# 
	size = size_, size_

	# Retrieve extension and mimetype of the file
	try:
		image_ext = os.path.splitext(image_.name)[1].lstrip('.').upper()
		assert image_ext in IMAGE_ENCODING_TYPES
		mimetype_ = mimetypes.guess_type(image_.name)
		if mimetype_ is not None: image_type = mimetype_[0]
	except: raise IOError('Image type is not supported')

	# Create tempfile to perform resize
	try: 
		tmp = tempfile.NamedTemporaryFile(delete=False)
		for line_ in image_:
			tmp.write(line_)
		tmp.close()
	except: raise IOError('Unable to create temp file')
	
	# Generate thumbnail
	try:
		img = Image.open(tmp.name)
		img.thumbnail(size, Image.ANTIALIAS)
	except: raise IOError('Unable to resize image')

	# Return resized image as a JPEG
	try:
		rstring = StringIO.StringIO()
		img.save(rstring, IMAGE_ENCODING_TYPES[image_ext])
		rfile = InMemoryUploadedFile(
			rstring, None, image_.name, image_type, rstring.len, None)
	except: raise IOError('Unable to write image to disk')

	# Delete temp file
	try: os.remove(tmp.name)
	except: raise IOError('Unable to delete temp file')

	return rfile


class SiteContent(models.Model):
	'''Model used for HTML site content'''

	title = models.CharField(max_length=512)
	url_stub = models.CharField('Permalink', 
		max_length=128, null=True, blank=True)
	content_abstract = models.TextField('Summary', 
		null=True, blank=True)
	content = models.TextField('Content', 
		null=True, blank=True)
	created = models.DateTimeField('Date Created', editable=False)
	modified = models.DateTimeField('Date Modified', 
		null=True, blank=True, editable=False)
	published = models.NullBooleanField('Show?')

	class Meta:
		verbose_name = 'HTML'
		verbose_name_plural = 'Pages and Articles'

	def __unicode__(self):
		s_ = [self.title]
		return ' : '.join(s_)

	def save(self, *args, **kwargs):
		'''Save a copy of the content'''

		# Add created and modified times
		if not self.created:
			self.created = datetime.datetime.utcnow().replace(tzinfo=utc)

		# Check to see if the content is in the database,
		# if so, save the previous draft into the history
		try: 
			db_version = SiteContent.objects.get(pk=self.pk)
			old_version = PreviousVersion(entry=self,
				content=db_version.content,
				modified=self.modified)
			old_version.save()
		except: pass

		self.modified = datetime.datetime.utcnow().replace(tzinfo=utc)

		super(SiteContent, self).save(*args, **kwargs)


class SiteImage(models.Model):
	'''Model used for HTML image content'''

	title = models.CharField(max_length=512)
	alt_text = models.CharField(max_length=256, null=True, blank=True)
	imagefile = models.ImageField(upload_to='images/original/%Y/%m/%d/')
	thumbnail = models.ImageField(upload_to='images/thumb/%Y/%m/%d/', 
		null=True, blank=True, editable=False)
	htmlimage = models.ImageField(upload_to='images/html/%Y/%m/%d/', 
		null=True, blank=True, editable=False)
	created = models.DateTimeField(editable=False)

	class Meta:
		verbose_name = 'Image'
		verbose_name_plural = 'Images'

	def __unicode__(self):
		s_ = [self.title,]
		if self.alt_text: s_.append(self.alt_text)
		return ' : '.join(s_)

	def save(self, *args, **kwargs):
		'''Create an image thumbnail and an image sized to the layout
			of the website. Commit changes to the database.'''

		# Create thumbnail and html images
		self.htmlimage = resizeImage(self.imagefile, settings.IMAGE_SIZES['article'])
		self.thumbnail = resizeImage(self.htmlimage, settings.IMAGE_SIZES['thumbnail'])
		if not self.created:
			self.created = datetime.datetime.utcnow().replace(tzinfo=utc)
		super(SiteImage, self).save(*args, **kwargs)

@receiver(post_delete, sender=SiteImage)
def deleteImageFiles(sender, instance, using, **kwargs):
	'''Delete image and thumbnails from disk'''

	# Delete the files associatd with the image
	# 1.) original, 2.) thumbnail, 3.) html image
	try: instance.imagefile.storage.delete(instance.imagefile.path)
	except: IOError('Unable to delete original image file')
	try: instance.thumbnail.storage.delete(instance.thumbnail.path)
	except: IOError('Unable to delete thumbnail')
	try: instance.htmlimage.storage.delete(instance.htmlimage.path)
	except: IOError('Unable to delete thumbnail')


class PreviousVersion(models.Model):
	'''Model used to store previous version of HTML site content'''

	entry = models.ForeignKey(SiteContent, related_name='previous_versions')
	content = models.TextField('Content', null=True, blank=True)
	modified = models.DateTimeField('Date Modified', null=True, blank=True)

	def __unicode__(self):
		s_ = [self.entry.title, 
			datetime.datetime.strftime(self.modified, '%Y/%m/%d')]
		return ' : '.join(s_)