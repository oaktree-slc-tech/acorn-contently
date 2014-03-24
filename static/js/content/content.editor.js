// Guru Labs - Content Editor
// Copyright 2013 - Rob Oakes <roakes@gurulabs.com>
// All Rights Reserved
// Requirements - Underscore.js, jQuery, Backbone.js, GuruLabs Base
var Content = Content || {
	Models: {},
	Collections: {},
	Views: {},
};



// Content Models

Content.Models.PageContentModel = GuruLabs.Models.BaseModel.extend({
	// Base model for Guru Labs CMS models

	initialize: function(attributes, options) {
		GuruLabs.Models.BaseModel.prototype.initialize.apply(this, attributes, options);
	},
});


Content.Models.SimpleContentPage = Content.Models.PageContentModel.extend({
	// Content model appropriate for simple HTML pages

	createurl: undefined,
	updateurl: undefined,
	defaults: {
		title : '',
		parent : null,
		url_stub : '',
	},
	initialize: function(attributes, options) {
		options = options || {};
		Content.Models.PageContentModel.prototype.initialize.apply(
			this, attributes, options);
		this.createurl = options.createurl;
		this.updateurl = options.updateurl;
	},
	url: function() {
		if (this.isNew()) return(this.createurl);
		return this.updateurl;
	},

	// initialize : function(options) {
	//	options || (options={});
		// this.pagecategories = new ContentCategoryCollection();
	// },
	// initModelEvents : function() {
	//	this.listenTo(this, 'change:title', this.saveModel.bind(this));
	//	this.listenTo(this, 'change:parent', this.saveModel.bind(this));
	//	this.listenTo(this, 'change:url_stub', this.saveModel.bind(this));
	// 	this.listenTo(this, 'server:sync', this.serverSync.bind(this));
	// },
	// requiredFields : function() { return ['title',] },
	// pageurl : undefined,
	// contentview : undefined,
	// setContentView : function(viewref) { this.contentview = viewref; },
	// url : function() {
	// 	if (!_.isUndefined(this.pageurl)) return this.pageurl;
	// },
	// apiRequest : function(mupdates) {
	//	return api_request(this, mupdates);
	// },
	// setPageUrl : function(pageurl) { this.pageurl = pageurl; },
	// setCategorySearchUrl : function(categorysearchurl) { 
	//	this.pagecategories.setCategorySearchUrl(categorysearchurl);
	// },
	// setCategoryUrl : function(categorymanageurl) {
	//	this.pagecategories.setCategoryUrl(categorymanageurl);
	// },
	// addCategory : function(cmodel) { this.pagecategories.add(cmodel); },
	// serverSync : function(response) {
	//	if (!_.isUndefined(response.href)) this.setPageUrl(response.href);
	// 	if (!_.isUndefined(response['category-href'])) this.setCategoryUrl(response['category-href']);
	// }
});


Content.Models.ContentPage = Content.Models.SimpleContentPage.extend({
	// CMS content model appropriate for pages with mixed blocks of content: text, images,
	//	maps, interactive elements, etc.

	defaults : {
		title : '',
		parent : null,
		summary : '',
		url_stub : '',
	},
	initialize : function(attributes, options){
		options || (options = {});
		Content.SimpleContentPage.prototype.initialize.apply(this, attributes, options);
		var pmodel = this;
		// this.initModelEvents();
		this.pagecontent = new PageContentCollection();
		// this.pagecategories = new ContentCategoryCollection();
		// this.listenTo(this, 'change:summary', this.saveModel.bind(this));
		this.listenTo(this.pagecontent, 'pageorder:changed', function(){
			pmodel.trigger('pageorder:changed');
		});
		// this.listenTo(this, 'server:sync', this.contentSync.bind(this));
	},
	// setContentUrl : function(contenturl) {
	//	this.pagecontent.setContentUrl(contenturl)
	// },
	// addContent : function(cmodel) { this.pagecontent.add(cmodel); },
	// contentSync : function(response) {
	//	if (!_.isUndefined(response['content-href'])) this.setContentUrl(response['content-href']);
	// }
});


Content.Models.PageContentBlock = Content.Models.PageContentModel.extend({
	// Model which can be used as a page content block

	defaults : {
		'order' : 0,
		'content' : '',
	},
	page: undefined,
	ctype : undefined,
	setPage : function(pageref) {
		if (!_.isUndefined(pageref)) this.page = pageref;
	},
	// requiredFields : function() {
	//	return ['order',]
	// },
	// initialize : function(options) {
	//	var model = this;
	//	this.listenTo(this, 'change:order', this.saveModel.bind(this));
	//	this.listenTo(this, 'change:content', this.saveModel.bind(this));
	// },
	url : function() { return this.page.url(); },
	// apiRequest : function(mupdates) {
	//	var mdata = api_request(this, mupdates);
	//	mdata['content-type'] = this.ctype;
	// 	return mdata;
	// },
	setContentType : function(ctype) {
		if (!_.isUndefined(ctype)) this.ctype = ctype;
	}, 
});



// Content Page Managers

Content.Views.SimpleContentPageView = GuruLabs.Views.FormView.extend({
	// Content model view appropriate for simple HTML content. Provides methods for 
	// loading model data by scraping a page or form. Model data is loaded by parsing
	// the model keys and looking for an element with a matching name.

});

Content.Views.ContentPageView = Content.Views.SimpleContentPageView.extend({

	// initialize: function(options){
	// 	options || (options = {});
	// 	var contentview = this;
	// 	this.initViewEvents();
	// 	_.bindAll(this, 'updateSummary');
	// 	this.listenTo(this.model.pagecontent, 'content:reorder', this.reorderContent.bind(this));
	// 	this.listenTo(this.model, 'pageorder:changed', this.updatePageOrder.bind(this));
	// },
	// events : {
	// 	'change #id_summary' : 'updateSummary',
	// 	'change #id_url_stub' : 'updateUrlStub',
	// 	'click #btn_savecontent' : 'savePage',
	// 	'click #btn_pagedelete' : 'deletePage',
	// },
	// updateSummary : function() { this.model.set('summary', this.$('#id_summary').val() ); },
	// savePage : function() {
	// 	this.model.pagecontent.forEach(function(model){ 
	// 		model.view.saveContent(model.view.$('.redactor-edit')); 
	// 	});
	// },
	// reorderContent : function(sid, sorder, did, dorder, dposition) {
	// 	var source, dest, collection, counter;
	// 	source = this.model.pagecontent.get(sid);
	// 	dest = this.model.pagecontent.get(did);
	// 	if ((!_.isUndefined(source)) & (!_.isUndefined(dest))) {
	// 		if (dposition == 'before') dest.view.$el.before(source.view.$el);
	// 		else dest.view.$el.after(source.view.$el);
	// 	}
	// 	this.model.trigger('pageorder:changed');
	// },
	// updatePageOrder : function() {
	// 	var counter = 1;
	// 	var collection = this.model.pagecontent;
	// 	this.$('.page-content').each(function(){
	// 		var container = $(this);
	// 		var cid = container.attr('content-id');
	// 		if (!_.isUndefined(cid)) {
	// 			var cmodel = collection.get(cid);
	// 			if (!_.isUndefined(cmodel)) cmodel.set('order', counter);
	// 		}
	// 		counter += 1;
	// 	});
	// },
});



// HTML Content - Edit

Content.Views.SimpleRedactorEditor = GuruLabs.Views.BaseView.extend({
	// Redactor HTML editing view suitable for simple HTML page content models.
	// For models that make use of multiple content blocks, use the Redactor editor class.

 	// View properties
 	fieldname: 'content',			// Mode field name
 	autosave_timerid: undefined,	

 	// Content changed
 	content_changed: false,

 	// Initialization
 	initialize: function(options) {
 		options = options || {};

 		// View options
 		_.defaults(options, _.extend(this.odefaults, _.pick(this, 'fieldname')));
 		var seditor = this;
 		this.fieldname = options.fieldname
 		
 		// Initialize editor and events
 		this.initRedactor(this.$el);
 		this.listenTo(this, 'content:save', function(){
 			seditor.saveContent(this.$el);
 		});
 	},

 	initRedactor: function(celement) {
 		var reditor = this;
 		celement.redactor({
 			tidyHtml: false,
 			changeCallback: function(html) { 
 				reditor.saveContent(html);
 				reditor.trigger('content:changed', true);
 			}
 		});
 		this.model.attributes['content'] = celement.redactor('get');
 	},

 	contentChanged : function(cstatus) { if (cstatus) this.content_changed = cstatus; },
	saveContent : function(html) { this.model.set(this.fieldname, html); },

});

// var RedactorEditor = SimpleRedactorEditor.extend({
	
// 	// Initialization
// 	initialize: function(options){

// 		this.initViewEvents();
// 		if (_.isFunction(this.model.setView)) this.model.setView(this);

// 		// Initialize redactor and CMS controls
// 		var reditor = this;
// 		if (!_.isUndefined(this.$el)) {
			
// 			this.initRedactor(this.$('.redactor-edit'));

// 			// Set editor save content every 30 seconds
// 			if (_.isUndefined(this.autosave_timerid))
// 				this.autosave_timerid = setInterval(function(){
// 					if (reditor.content_changed) reditor.trigger('content:save');
// 				}, 30000);
			
// 			// Add additional CMS buttons
// 			this.$('ul.redactor_toolbar').prepend('<li class="redactor_separator"></li>');
// 			this.$('ul.redactor_toolbar')
// 				.prepend(this.btn_template_left({  'name' : 'cmsmove', 'description' : 'Change Order' }));
// 			this.$('ul.redactor_toolbar').append(this.btn_template_right({ 
// 				'name' : 'cmsdelete', 'rpos' : '2.5px', 'description' : 'Delete Content Block'
// 			}));

// 			// Re-order content block
// 			var cmsmove = this.$('.cmsmove');
// 			cmsmove.attr('draggable', true);
// 			cmsmove.on({
// 				dragstart: function(event) {
// 					// Show drop zones
// 					var control = $(this);
// 					$('.content-dropzone').show();
// 					$('hr.separator.content').hide();
// 					$('.redactor_editor').attr('contenteditable', false);
// 					// Add data to the drag/drop event
// 					event.originalEvent.dataTransfer
// 						.setData('id', reditor.model.get('id'));
// 					event.originalEvent.dataTransfer
// 						.setData('order', reditor.model.get('order'));
// 					// Set drag image position
// 					var pos_x, pos_y;
// 					var offset = reditor.$el.offset();
// 					event.originalEvent.dataTransfer.setDragImage(reditor.el, 10, 10);
// 					reditor.$el.addClass('dragmove');
// 					if (!_.isUndefined(reditor.model.page)) {
// 						if (reditor.model.get('order') == reditor.model.page.minOrder())
// 							reditor.$('.content-dropzone.before').hide();
// 						if (reditor.model.get('order') == reditor.model.page.maxOrder())
// 							reditor.$('.content-dropzone.after').hide();
// 					}
// 				},
// 				dragend: function(event) {
// 					event.preventDefault();
// 					$('.content-dropzone').hide();
// 					reditor.$el.removeClass('dragmove');
// 					$('hr.separator').show();
// 					$('.redactor_editor').attr('contenteditable', true);
// 				},
// 			});

// 			// Drag and drop events - drop zones
// 			this.$('.content-dropzone').on({
// 				dragover : function(event) {
// 					event.preventDefault();
// 				},
// 				dragenter : function(event) {
// 					event.stopPropagation();
// 					event.preventDefault();
// 					$(this).addClass('over');
// 				},
// 				dragleave : function(event) {
// 					event.stopPropagation();
// 					event.preventDefault();
// 					$(this).removeClass('over');
// 				},
// 				drop: function(event) {
// 					event.preventDefault();
					
// 					var sid, sorder, did, dorder, dposition;
// 					var control = $(this);
					
// 					// Source and destination data
// 					sid = event.originalEvent.dataTransfer.getData('id');
// 					sorder = event.originalEvent.dataTransfer.getData('order');
// 					did = reditor.model.get('id');
// 					dorder = reditor.model.get('order');
					
// 					// Before or after the destination
// 					if (control.hasClass('before')) dposition = 'before';
// 					else dposition = 'after';
// 					if (!_.isUndefined(reditor.model.collection))
// 						reditor.model.collection.trigger('content:reorder', 
// 							sid, sorder, did, dorder, dposition);
// 					$(this).removeClass('over');
// 				}
// 			});
// 		}
		
// 		// Model and view events
// 		this.listenTo(this.model, 'change:order', this.updateOrder.bind(this));		
// 		this.listenTo(this, 'content:save', function(){
// 			this.saveContent(reditor.$('.redactor-edit'));
// 		});
// 		this.listenTo(this, 'content:changed', this.contentChanged.bind(this));
// 		this.listenTo(this.model, 'destroy', this.removeEditor.bind(this));

// 		// Context binding
// 		_.bindAll(this, 'removeContentBlock');
// 	}, 
// 	events : {
// 		'click .cmsdelete' : 'removeContentBlock',
// 	},
// 	updateOrder : function() { this.$el.attr('order', this.model.get('order')); },
// 	updateId : function() { this.$el.attr('id', this.model.get('id')); },
// 	removeContentBlock : function() {
// 		var model = this.model;
// 		var notification_prompt = 'Do you wish to delete this content block?';
// 		var btn_text = 'Remove Block';
// 		var onconfirm = function() { model.page.remove(model); }
// 		var oncancel = function() { };
// 		this.trigger('notification:prompt', notification_prompt, btn_text, onconfirm, oncancel);
// 	},
// 	removeEditor : function() {
// 		var view = this;
// 		this.removeView({
// 			afterFadeout : function() { view.model.page.trigger('pageorder:changed'); },
// 		});
// 	},
// 	setFocus : function(animate) {
// 		// Scroll to the view
// 		animate || (animate = true);
// 		if (animate) {
// 			$('html', 'body').animate({ scrollTop : this.$el.offset().top, }, 300);
// 		}
// 		this.$('.redactor-edit').redactor('focus');
// 	},
// });


// Page Content Collection

// var PageContentCollection = Backbone.Collection.extend({
// 	model: PageContentBlock,
// 	contenturl: undefined,
// 	initialize: function(options) {
// 		options || (options = {});
// 		var collection = this;
// 		if (_.has(options, 'contenturl')) this.contenturl = options.contenturl;
// 		this.listenTo(this, 'add', this.initCollectionEvents.bind(this));
// 		this.listenTo(this, 'remove', function(model){ model.destroy() });
// 	},
// 	url: function() { return this.contenturl },
// 	initCollectionEvents : function(object) {
// 		if (_.isFunction(object.setPage)) object.setPage(this);
// 	},
// 	setContentUrl : function(contenturl) { this.contenturl = contenturl; },
// 	minOrder: function() {
// 		return this.min(function(model){ return Number(model.get('order')) }).get('order');
// 	},
// 	maxOrder: function() {
// 		var cmodel = this.max(function(model){ return Number(model.get('order')) });
// 		if (!_.isUndefined(cmodel)) {
// 			if (_.isObject(cmodel)) return cmodel.get('order')
// 		}
// 		return 0
// 	},
// });