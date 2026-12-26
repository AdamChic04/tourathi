/// Shows the simulation page: in a web view on phones, in a frame on the web.
library;

export 'simulation_view_io.dart'
    if (dart.library.js_interop) 'simulation_view_web.dart';
