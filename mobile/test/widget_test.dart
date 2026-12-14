import 'package:flutter_test/flutter_test.dart';
import 'package:bhoomidrishti_mobile/main.dart';

void main() {
  testWidgets('BhoomiDrishti app smoke test', (WidgetTester tester) async {
    // Build the app and verify it starts without crashing.
    // Auth state is uninitialized in test context so we expect the LoginScreen.
    // Full integration tests require a running backend and test fixtures.
    await tester.pumpWidget(const BhoomiDrishtiApp());
    expect(find.byType(BhoomiDrishtiApp), findsOneWidget);
  });
}
