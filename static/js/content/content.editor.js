// Guru Labs - Content Editor
// Copyright 2013 - Rob Oakes <roakes@gurulabs.com>
// All Rights Reserved
// Requirements - Underscore.js, jQuery, Backbone.js, Redactor, GuruLabs Base
var Content = Content || _.clone(GuruLabs.namespace_structure, { deep: true });



// Content Models

Content.Models.PageContentModel = GuruLabs.Models.BaseModel.extend({
	// Base model for Guru Labs CMS models

	initialize: function(attributes, options) {
		options = options || {};
		GuruLabs.Models.BaseModel.prototype.initialize.apply(this, [attributes, options]);
	},
});


Content.Models.SimpleContentPage = Content.Models.PageContentModel.extend({
	// Content model appropriate for simple HTML pages

	defaults: {
		title : '',
		parent : null,
		url_stub : '',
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
		options = options || {};
		var pmodel = options.PageContentModel;
		Content.Models.SimpleContentPage.prototype.initialize.apply(this, [attributes, options]);
		this.pagecontent = {};
		_.each(options.pagecontent, function(collection, cname){
			pmodel.addContentCollection(cname, collection);
		});
	},
	toJSON: function(options) {
		options = options || {};
		var mjson = Content.Models.SimpleContentPage.prototype.toJSON.apply(this, [options,]);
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
		_.defaults(options, _.extend({}, _.pick(this, 'ctype')));
		Content.Models.PageContentModel.prototype.initialize.apply(this, [attributes, options]);
		this.ctype = options.ctype;
	},
	toJSON: function(options) {
		options = options || {};
		var mjson = Content.Models.PageContentModel.prototype.toJSON.apply(this, [options,]);
		if (!_.has(mjson, 'ctype')) mjson['ctype'] = this.ctype
		return mjson;
	},
	setContentView: function(cview) { this.contentview = cview; },
	getContentView: function(cview) { return this.contentview },
});



// HTML Content - Edit

Content.Views.RedactorEditor = GuruLabs.Views.BaseModelView.extend({
	// 	Redactor HTML editing view suitable for simple HTML page content models.
	// 	For models that make use of multiple content blocks, use the Redactor editor class.

	// 	@option init_editor (default=true): Create the editor at the same time that the
	//		view is initialized

	//	@option fieldname (default="content"): Model fieldname to be used for editor content
	// 	@property editor_classname (default="redactor-edit"): The classname used to 
	//		identify the editor text-area.

	//	@option minimaleditor (default=false): Launch the editor without a top-toolbar.
	//		Formatting toolbar appears when text is highlighted.
	//	@option minimaleditor_buttons (default=['bold', 'italic', 'unorderedlist']):
	//		List of buttons which should be available to the editor when launced in minimal mode
	//	@option toolbar (default=true): Preference which controls whether the toolbar is displayed
	//	@option tidyhtml (default=false): Preference which controls whether any sort of HTML
	//		preprocessing happens to the editor content.

	// Initialization options
	init_editor: true,

 	// View properties
 	fieldname: 'content',			// Model field name
 	autosave_timerid: undefined,	

 	minimaleditor: false,		// Launch the editor without a visible top toolbar
 	minimaleditor_buttons: [	// Buttons available to the editor when launched in minimal mode
 			'bold', 'italic', 'unorderedlist',
 		],
 	tidyhtml: false,
 	toolbar: true,

 	// Content changed
 	content_changed: false,

 	// UI references
 	editor_classname: 'redactor-edit',	// Classname used to identify the editor text-area
 	$editor: undefined,

 	// Initialization
 	initialize: function(options) {
 		options = options || {};

 		// View options
 		_.defaults(options, _.extend({}, {
 			init_editor: this.init_editor,
 			fieldname: this.fieldname,
 			editor_classname: this.editor_classname,
 			minimaleditor: this.minimaleditor,
 			minimaleditor_buttons: this.minimaleditor_buttons,
 			toolbar: this.toolbar,
 		}));
 		var seditor = this;
 		this.init_editor = options.init_editor;
 		this.fieldname = options.fieldname;
 		this.editor_classname = options.editor_classname;
 		this.minimaleditor = options.minimaleditor;
 		this.minimaleditor_buttons = options.minimaleditor_buttons;
 		this.toolbar = options.toolbar;
 		
 		// Initialize editor and events
 		if (this.init_editor) this.initView();
 		this.listenTo(this, 'content:save', function(){
 			seditor.saveContent(this.$el);
 		});
 		this.listenTo(this.model, 'destroy', this.removeView.bind(this));
 	},

 	initView: function() {
 		// Initialize view and UI references
 		if (this.$el.hasClass(this.editor_classname)) this.$editor = this.$el;
 		else this.$editor = this.$('.'+this.editor_classname);
 		if (this.$editor.length > 0) this.initRedactor();
 		else throw new Error('initView: Please provide a valid editor classname');
 	},

 	initRedactor: function() {
 		// 	Initialize redactor editor
 		
 		// 	@input celement (jQuery Element): The element used to initialize the editor.
 		//		This may be the text-area which contains the HTML data or a container element
 		//		which contains the text-area. In both cases, the text-area element must contain
 		//		the editor classname specified in the view options.
 		var reditor = this;
		this.$editor.redactor({
 			tidyHtml: this.tidyhtml,
 			changeCallback: function(html) { 
 				reditor.saveContent(html);
 				reditor.trigger('content:changed', true);
 			},
 			air: this.minimaleditor,
 			toolbar: this.toolbar,
 		});
 		// Add element data to the model
 		this.model.attributes[this.fieldname] = this.$editor.redactor('get');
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


// Content Manager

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
		_.defaults(options, _.extend({}, _.pick(this, 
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
		this.listenTo(this.model, 'sync:response', this.syncServerResponse.bind(this));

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
				var cmodel = new Content.Models.PageContentBlock(
					{ id: cid, order: corder, }, { ctype: ctype });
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

	syncServerResponse: function(sresponse) {
		// Process data sent from the server: retrieve new model ID tags
		sresponse = sresponse || {};
		var contentmanager = this;
		if (_.has(sresponse, 'contentblock_id')) {
			_.each(sresponse.contentblock_id, function(cid, cindex){
				var cmodel = contentmanager.collection.at(cindex-1)
				if (!_.isUndefined(cmodel)) cmodel.set('id', cid);
			});
		}
	}

});


// Page Content Collection

Content.Collections.PageContentCollection = GuruLabs.Collections.BaseModelCollection.extend({
 	model: Content.Models.PageContentBlock,
 	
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