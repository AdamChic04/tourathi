/// Starts independent initialization together. Saved map pins must be restored
/// after geography is loaded so their governorate checks use the real bounds.
Future<void> initializeStartupTasks({
  required Future<void> Function() loadCatalog,
  required Future<void> Function() loadGeography,
  required Future<void> Function() restorePins,
  required Future<void> Function() initializeServices,
}) async {
  await Future.wait<void>([
    Future<void>.sync(loadCatalog),
    Future<void>.sync(loadGeography).then((_) => restorePins()),
    Future<void>.sync(initializeServices),
  ], eagerError: true);
}
