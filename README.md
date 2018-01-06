# Oak-Tree Contently
Oak-Tree content base application which contains models, views, helper functions and JavaScript to help in the creation of content models for Oak-Tree sites. Content models defined from Contently components are intended to be simple without complex version history or editor dependencies. For a full CMS capable of complex layouts and customizability, use Wagtail.

Features:

* models for creating simple HTML, markup, or programmatic content in a uniform way
* HTML editor based on Redactor which can be used for editing simple HTML content
* code editor based on ACE for editing programmatic or markup based content



## Dependencies
When integrated into a web project, Contently requires the following Oak-Tree libraries be present inside the project's `lib` folder:

* `lib/guru`: base project with foundation model, view, and form components that extend Django to work with frontend frameworks and provide the building blocks for sites that follow Oak-Tree conventions
* `lib/secure`: secure/encypted fields and methods which make it easy to build JSON over REST API endpoints



## JavaScript Processing Tasks
If you plan on using the ACE code editor components of Contently, JavaScript pre-processing is required. A task needs to be created to concatenate, minify, and copy the ACE JavaScript and CSS assets from the `jslib` folder to an appropriate location in the `static` tree. By convention, this type of JavaScript processing is done using GulpJS and tasks are defined in the root of a project. For task requirements and a sample GulpJS task, please see the Contently documentation (available in the `docs` folder).