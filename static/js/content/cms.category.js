// // Guru RLabs - Category Manager
// // Copyright 2013 - Rob Oakes <roakes@gurulabs.com>
// // All rights reserved
// // Requirements - Underscore.js, jQuery, Backbone.js

// // Category Model
// var ContentCategory = PageContentModel.extend({
// 	defaults : {
// 		'title' : '',
// 		'description' : '',
// 	},
// 	initialize : function(options) {
// 		this.listenTo(this, 'category:attach', this.attachCategory.bind(this));
// 	},
// 	page: undefined,
// 	apiRequest: function() { return this.toJSON(); },
// 	url: function() { return this.page.url() },
// 	attachCategory: function() {
// 		this.save(_.keys(this.attributes), { attach: true, });
// 	},
// });

// var ContentCategoryView = ContentViewBase.extend({
// 	initialize: function(options) {
// 		var categoryview = this;
// 		if(_.isFunction(this.model.setView)) this.model.setView(categoryview);
// 		this.listenTo(this.model, 'change:id', function(){
// 			this.$el.attr('value', this.model.get('id'));
// 		});
// 		this.listenTo(this.model, 'change:title', function(){
// 			this.$('div.label').text(this.model.get('title')); 
// 		});
// 		this.listenTo(this.model, 'destroy', this.removeView.bind(this));
// 		this.listenTo(this, 'update:view', function(){
// 			categoryview.model.trigger('change:id change:title');
// 		});
// 		_.bindAll(this, 'removeCategory');
// 	},
// 	events : {
// 		'click .cmsremove' : 'removeCategory',
// 	},
// 	removeCategory : function() { this.model.destroy(); },
// });

// var ContentCategoryManager = Backbone.View.extend({
// 	initialize: function(options) {
// 		var categorymanager = this;
// 		var categorymodel = this.model;
		
// 		// Configure templates
// 		if (_.isFunction(options.template_searchresults))
// 			this.template_searchresults = options.template_searchresults;
		
// 		// Setup and configure autocomplete
// 		this.$('.autocomplete-search').autocomplete({
// 			minLength: 2,
// 			maxLength: 5,
// 			source: function(term, response) {
// 				$.post(categorymodel.pagecategories.searchurl, JSON.stringify(term), function(data){
// 					response(data.results)
// 				}, 'json');
// 			},
// 			appendTo: categorymanager.$('.search-results'),
// 			select: function(event, ui) {
// 				var pcategory = new ContentCategory({
// 					id: ui.item.id,
// 					title: ui.item.title,
// 				});
// 				var control = categorymanager.$('.new-value').clone();
// 				control.removeClass('new-value empty-form');
// 				categorymanager.initCategoryView(pcategory, control);
// 				control.appendTo(categorymanager.$('.field-values'));
// 				pcategory.view.trigger('update:view');
// 				pcategory.trigger('category:attach');
// 				$(this).val(''); return false;
// 			},
// 		}).data( "ui-autocomplete" )._renderItem = function( ul, item ) {
// 			return $(categorymanager.renderSearchResponse(item)).appendTo(ul);
// 		};

// 		// Add existing categories to model
// 		this.$('.field-values .field-value').each(function(){
// 			var control = $(this);
// 			if (control.attr('value') != 'new') {
// 				// Create category model
// 				var pcategory = new ContentCategory({
// 					id : control.attr('value'),
// 					description : control.find('div.label').text(),
// 				});
// 				categorymanager.initCategoryView(pcategory, control)
// 			}
// 		});
// 	},
// 	template_searchresults : function() { return 'Search results' },
// 	renderSearchResponse : function(item) {
// 		return remove_newlines(this.template_searchresults(item));
// 	},
// 	initCategoryView : function(pcategory, control) {
// 		// Create category view
// 		var pview = new ContentCategoryView({
// 			model: pcategory,
// 			el: control,
// 		});
// 		// Add category to collection
// 		this.model.addCategory(pcategory);
// 	}
// });

// var ContentCategoryCollection = Backbone.Collection.extend({
// 	model: ContentCategory,
// 	searchurl: undefined,
// 	manageurl: undefined,
// 	initialize: function(options) {
// 		this.listenTo(this, 'add', this.initCollectionEvents.bind(this));
// 	},
// 	url: function() { return this.manageurl; },
// 	setCategoryUrl : function(manageurl) { this.manageurl = manageurl; },
// 	setCategorySearchUrl : function(searchurl) { this.searchurl = searchurl; },
// 	initCollectionEvents : function(object) {
// 		if (_.isFunction(object.setPage)) object.setPage(this);
// 	}
// });