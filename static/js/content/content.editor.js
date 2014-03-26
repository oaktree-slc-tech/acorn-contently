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

	createurl: undefined,
	updateurl: undefined,

	initialize: function(attributes, options) {
		options = options || {};
		GuruLabs.Models.BaseModel.prototype.initialize.apply(this, attributes, options);
		this.createurl = options.createurl;
		this.updateurl = options.updateurl;
	},
});


Content.Models.SimpleContentPage = Content.Models.PageContentModel.extend({
	// Content model appropriate for simple HTML pages

	defaults: {
		title : '',
		parent : null,
		url_stub : '',
	},
	url: function() {
		if (this.isNew()) return(this.createurl);
		return this.updateurl;
	},
});


Content.Models.ContentPage = Content.Models.SimpleContentPage.extend({
	// CMS content model appropriate for pages with mixed blocks of content: text, images,
	//	maps, interactive elements, etc.

	// @method override toJSON: Serialize model data to JSON. Includes content data.

	defaults : {
		title : '',
		parent : null,
		summary : '',
		url_stub : '',
	},
	initialize : function(attributes, options){
		options || (options = {});
		_.defaults(options, { pagecontent : {} });
		var pmodel = this;
		Content.Models.SimpleContentPage.prototype.initialize.apply(this, attributes, options);
		this.pagecontent = {};
		_.each(options.pagecontent, function(collection, cname){
			pmodel.addContentCollection(cname, collection);
		});
	},
	toJSON: function() {
		var mjson = Content.Models.SimpleContentPage.prototype.toJSON.apply(this);
		_.each(this.pagecontent, function(rcollection, rname){
			mjson[rname] = rcollection.toJSON();
		});
		return mjson;
	},
	addContentCollection : function(cname, collection) {
		var pmodel = this;
		this.addCollection('pagecontent', cname, collection);
	},
});


Content.Models.PageContentBlock = Content.Models.PageContentModel.extend({
	// Model which can be used as a page content block

	ctype : undefined,
	contentview: undefined,

	defaults : {
		'order' : 0,
		'content' : '',
	},
	initialize: function(attributes, options) {
		options || (options = {});
		_.defaults(options, _.extend(this.odefaults, _.pick(this, 'ctype')));
		Content.Models.PageContentModel.prototype.initialize.apply(this, attributes, options);
		this.ctype = options.ctype;
	},
	setContentView: function(cview) { this.contentview = cview; },
	getContentView: function(cview) { return this.contentview },
});



// Content Page Managers

Content.Views.ContentPageView = GuruLabs.Views.FormView.extend({
	// Content model view appropriate for simple HTML content. Provides methods for 
	// loading model data by scraping a page or form. Model data is loaded by parsing
	// the model keys and looking for an element with a matching name.

});

// Content.Views.ContentPageView = Content.Views.SimpleContentPageView.extend({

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
// });



// HTML Content - Edit

Content.Views.RedactorEditor = GuruLabs.Views.BaseView.extend({
	// Redactor HTML editing view suitable for simple HTML page content models.
	// For models that make use of multiple content blocks, use the Redactor editor class.

	// @property editor_classname (default="redactor-edit"): The classname used to 
	//	identify the editor text-area.

 	// View properties
 	fieldname: 'content',			// Mode field name
 	autosave_timerid: undefined,	

 	// Content changed
 	content_changed: false,

 	// UI references
 	editor_classname: 'redactor-edit',	// Classname used to identify the editor text-area
 	$editor: undefined,

 	// Initialization
 	initialize: function(options) {
 		options = options || {};

 		// View options
 		_.defaults(options, _.extend(this.odefaults, _.pick(this, 'fieldname', 'editor_classname')));
 		var seditor = this;
 		this.fieldname = options.fieldname;
 		this.editor_classname = options.editor_classname;
 		
 		// Initialize editor and events
 		this.initRedactor(this.$el);
 		this.listenTo(this, 'content:save', function(){
 			seditor.saveContent(this.$el);
 		});
 		this.listenTo(this.model, 'destroy', this.removeView.bind(this));
 	},

 	initRedactor: function(celement) {
 		// Initialize redactor
 		// @input celement (jQuery Element): The element used to initialize the editor.
 		//	This may be the text-area which contains the HTML data or a container element
 		//	which contains the text-area. In both cases, the text-area element must contain
 		//	the editor classname specified in the view options.
 		var reditor = this;
 		if (celement.hasClass(this.editor_classname)) this.$editor = celement;
 		else this.$editor = celement.find('.'+this.editor_classname);
 		if (this.$editor.length > 0) {
 			this.$editor.redactor({
	 			tidyHtml: false,
	 			changeCallback: function(html) { 
	 				reditor.saveContent(html);
	 				reditor.trigger('content:changed', true);
	 			}
	 		});
	 		// Add element data to the model
	 		this.model.attributes[this.fieldname] = this.$editor.redactor('get');
 		} else {
 			throw new Error('Please provide a valid base element for use with the editor');
 		}
 	},

 	addEditorButton: function(bname, btitle, baction, pos) {
 		// Add a button to the editor
 		// @input bname: Button name, added to the toolbar with class 're-bname'
 		// @input btitle: Button title
 		// @input baction (function): Button action
 		baction = baction || function(buttonName, buttonDOM, buttonObj, e) {};
 		pos = pos || 'buttonAdd';
 		this.$editor.redactor(pos, bname, btitle, baction);
 	},

 	getEditorButton: function(bname) {
 		// Retrieve a reference to an editor button
 		// @input bname: Name of the button reference to retrieve
 		return this.$editor.redactor('buttonGet', bname);
 	},

 	getEditorElement: function() {
 		// Return a reference to the editor container layer
 		return this.$editor.redactor('getBox');
 	},

 	contentChanged : function(cstatus) { if (cstatus) this.content_changed = cstatus; },
	saveContent : function(html) { this.model.set(this.fieldname, html); },
	setFocus: function(animate) {
		// Scroll to the top of the view and set the focus 
		animate || (animate = true);
		if (animate) {
			$('html', 'body').animate({ scrollTop : this.$el.offset().top }, 300);
		}
		this.$editor.redactor('focus');
	},

});

// Content.Views.RedactorEditor = Content.Views.SimpleRedactorEditor.extend({

//	initialize: function(options) {
//		options = options || {};
//		Content.Views.SimpleRedactorEditor.prototype.initialize.apply(this, attributes, options);
//	}

// });

Content.Views.ContentManager = GuruLabs.Views.BaseView.extend({
	// The content manager is used on pages where there are multiple types of content

	fieldname: undefined,
	
	content_container_selector: '.page-content',
	content_container_empty_classname: 'empty-form',
	content_container_last_classname: 'last-related',
	contenttype_attribute_name: 'content-type',
	contentid_attribute_name: 'content-id',

	content_dragmove: true,
	content_dropzone_selector: '.content-dropzone',
	content_separator_selector: 'hr.separator.content',
	content_dropzone_classname_before: 'before',
	content_dropzone_classname_after: 'after',

	dragmove_classname: 'dragmove',
	dragmove_over_classname: 'over',
	
	content: undefined,

	editor_selectors: '.redactor_editor',
	content_editors: {
		'html' : Content.Views.RedactorEditor,
	},

	events: {
		'click #btn_addcontent': 'addContent',
	},

	initialize: function(options) {
		options = options || {};
		var contentmanager = this;

		// Default options
		_.defaults(options, _.extend(this.odefaults, _.pick(this, 
			'fieldname', 'content_container_selector', 'contenttype_attribute_name',
			'contentid_attribute_name', 'content_container_empty_classname', 
			'content_dragmove', 'editor_selectors', 'content_editors')));
		this.fieldname = options.fieldname;
		this.content_container_selector = options.content_container_selector;
		this.contenttype_attribute_name = options.contenttype_attribute_name;
		this.contentid_attribute_name = options.contentid_attribute_name;
		this.content_container_empty_classname = options.content_container_empty_classname;
		this.content_dragmove = options.content_dragmove;
		this.editor_selectors = options.editor_selectors;
		this.content_editors = options.content_editors;

		// Create a collection for the content
		this.collection = new Content.Collections.PageContentCollection(
			[], { modelname: this.fieldname, });
		this.model.addContentCollection(this.collection.modelname, this.collection);

		// Find content and initialize editors
		this.$(this.content_container_selector).each(function(){
			celement = $(this);
			contentmanager.initContentEditor(celement);
		});

		// Editor/view events
		this.listenTo(this.collection, 'add', this.updatePageOrder.bind(this));
		this.listenTo(this.collection, 'remove', this.updatePageOrder.bind(this));
		this.listenTo(this.model, 'pageorder:changed', this.updatePageOrder.bind(this));

	},

	initContentEditor: function(celement) {
		// Initialize a content editor for a specific block of content: Creates a model
		// and adds the model to the view collection
		var contentmanager = this;
		// Check that the content element is not empty
		if (!celement.hasClass(this.content_container_empty_classname)) {
			// Check that content type is available
			var ctype = celement.attr(this.contenttype_attribute_name);
			if (_.has(this.content_editors, ctype)) {
				// ID and order attributes for content block model
				var cid = celement.attr(this.contentid_attribute_name);
				var corder = Number(celement.attr('order')) || Number(this.collection.maxOrder()+1);
				if ((cid == 'None')) cid = undefined;
				// Create model for the content
				var cmodel = new Content.Models.PageContentBlock({ id: cid, order: corder, });
				// Initialize content editor for model
				var cview = new this.content_editors[ctype]({
					el: celement,
					model: cmodel,
				});
				cmodel.setContentView(cview);
				// Add content model to collection
				this.collection.add(cmodel);
				// Content model events
				this.listenTo(cmodel, 'change', function(){
					// Trigger change events on contentmanager model
					contentmanager.model.trigger('change');		
				});
				this.listenTo(cmodel, 'change:order', function(){
					// Update the order attribute of the content element
					celement.attr('order', cmodel.get('order'));
				});
				// Initialize drag/drop
				if (this.content_dragmove) this.initContentViewDragDropEvents(cview);
				// Add remove button to content editor
				cview.addEditorButton('cmsdelete',
					'Remove content block', function(){
						cview.model.trigger('destroy', cview.model);
					});
				return cview;
			} else {
				throw new Error(
					'Content manager not able to find an editor for content type ' + ctype);
			}
		}
	},

	initContentViewDragDropEvents: function(cview) {
		// Initialize drag/drop functionality for controls within a view. Add a new 
		// button to the content editor, initialize drag events, initialize drop
		// events. Called for each content view controlled by the content manager.

		var contentmanager = this;
		cview.addEditorButton('cmsmove', 
			'Re-order content item', function(){}, 'buttonAddFirst');
		var cmsmove_element = cview.getEditorButton('cmsmove');
		
		// Drag start/end events
		cmsmove_element.on({
			dragstart: function(event) {
				// Show drop zones
				contentmanager.$(contentmanager.content_dropzone_selector).show();
				contentmanager.$(contentmanager.content_separator_selector).hide();
				// Make content editor widgets non-editable 
				contentmanager.$(contentmanager.editor_selectors).attr('contenteditable', false);
				// Add data to the drag/drop event - ID
				event.originalEvent.dataTransfer.setData('id', cview.model.id || cview.model.cid);
				event.originalEvent.dataTransfer.setData('order', cview.model.get('order') || 0);
				// Set drag image position
				var element_container = cview.getEditorElement();
				var pos_x, pos_y;
				var offset = element_container.offset();
				event.originalEvent.dataTransfer.setDragImage(element_container.get(0), 10, 10);
				element_container.addClass(contentmanager.dragmove_classname);
				if (cview.model.get('order') == contentmanager.collection.minOrder())
					cview.$(contentmanager.content_dropzone_selector
						+ '.' + contentmanager.content_dropzone_classname_before).hide();
				if (cview.model.get('order') == contentmanager.collection.maxOrder())
					cview.$(contentmanager.content_dropzone_selector
						+ '.' + contentmanager.content_dropzone_classname_after).hide()
			},
			dragend: function(event) {
				event.preventDefault();
				// Hide drop zones
				contentmanager.$(contentmanager.content_dropzone_selector).hide();
				contentmanager.$(contentmanager.content_separator_selector).show();
				// Make content editor widgets editable
				var element_container = cview.getEditorElement();
				element_container.removeClass(contentmanager.dragmove_classname);
				contentmanager.$(contentmanager.editor_selectors).attr('contenteditable', true);
			},
		});

		// Drop Events
		cview.$('.content-dropzone').on({
			dragover : function(event) { event.preventDefault(); },
			dragenter: function(event) {
				event.stopPropagation();
				event.preventDefault();
				$(this).addClass(contentmanager.dragmove_over_classname);
			},
			dragleave : function(event) {
				event.stopPropagation();
				event.preventDefault();
				$(this).removeClass(contentmanager.dragmove_over_classname);
			},
			drop : function(event) {
				event.preventDefault();
				var sid, sorder, did, dorder, dposition;
				var control = $(this);
				
				// Source and destination data
				sid = event.originalEvent.dataTransfer.getData('id');
				sorder = event.originalEvent.dataTransfer.getData('order');
				did = cview.model.id || cview.model.cid;
				dorder = cview.model.get('order') || 0;
				
				// Before or after the destination
				var dposition = 'after'
				if (control.hasClass(contentmanager.content_dropzone_classname_before))
					dposition = 'before';
				contentmanager.reorderContent(sid, sorder, did, dorder, dposition);
				control.removeClass(contentmanager.dragmove_over_classname);
			}
		});
		
	},

	addContent: function() {
		var contentmanager = this;
		// Create a new container for the content
		var econtainer = contentmanager.$(contentmanager.content_container_selector
			+ '.' + contentmanager.content_container_empty_classname);
		var mcontainer = econtainer.clone().removeClass(contentmanager.content_container_empty_classname 
			+ ' ' + contentmanager.content_container_last_classname);
		// Add to the DOM
		econtainer.before(mcontainer);
		var cview = contentmanager.initContentEditor(mcontainer);
		cview.setFocus();
	},

	reorderContent: function(sid, sorder, did, dorder, dposition) {
		// Reorder the order of content block objects after a drag/drop event
		// @input sid: Source id (element to be moved)
		// @input sorder: Original order number of the source
		// @input did: Destination id
		// @input dorder: Original order number of the destination
		// @input dposition: Whether the block should be added before or after
		//	the destination.

		var source, dest;
		// Source and destination models
		source = this.collection.get(sid);
		dest = this.collection.get(did);
		if ((!_.isUndefined(source)) & (!_.isUndefined(dest))) {
			// Source and destination views
			var sview, dview, sindex, dindex, sdindex;
			sview = source.getContentView();
			dview = dest.getContentView();
			// Retrieve index of the source model
			sindex = this.collection.indexOf(source);
			// Remove source from collection
			this.collection.remove(source, { silent: true, });
			// Retrieve index of the destination model
			dindex = this.collection.indexOf(dest);
			// Update content position
			if (dposition == 'before'){
				// Move source before destination
				dview.$el.before(sview.$el);
				if (dindex > 0) sdindex = dindex-1;
				else sdindex = 0;
			} else {
				// Move source after the destination
				dview.$el.after(sview.$el);
				sdindex = dindex+1;
			}
			// Add source model to colleciton at appropriate location
			this.collection.add(source, { at: sdindex, silent: true });
			// Trigger an update of the collection
			this.model.trigger('pageorder:changed');
		}
	},

	updatePageOrder: function() {
		var contentmanager = this;
		this.collection.each(function(bmodel, bkey){ bmodel.set('order', Number(bkey+1)); });
	},

});
	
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

Content.Collections.PageContentCollection = GuruLabs.Collections.BaseModelCollection.extend({
 	model: Content.Models.PageContentBlock,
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
 	minOrder: function() {
 		return this.min(function(model){ return Number(model.get('order')) }).get('order');
 	},
 	maxOrder: function() {
 		var cmodel = this.max(function(model){ return Number(model.get('order')) });
 		if (!_.isUndefined(cmodel)) {
 			if (_.isObject(cmodel)) return cmodel.get('order')
 		}
 		return 0
 	},
});