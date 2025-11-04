import 'package:flutter/material.dart';
import 'package:mobile_scanner/mobile_scanner.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

class MarkAttendance extends StatefulWidget {
  const MarkAttendance({Key? key}) : super(key: key);

  @override
  State<MarkAttendance> createState() => _MarkAttendanceState();
}

class _MarkAttendanceState extends State<MarkAttendance> {
  bool isLoading = false;
  bool isDetected = false;
  String scannedUSN = '';

  final supabase = Supabase.instance.client;
  final MobileScannerController cameraController = MobileScannerController();

  Future<void> markAttendance(String usn) async {
    setState(() => isLoading = true);
    try {
      await supabase.from('attendance').insert({
        'usn': usn,
        'status': 'Present',
      });

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Attendance marked successfully!')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    } finally {
      setState(() => isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Mark Attendance'),
        actions: [
          IconButton(
            icon: const Icon(Icons.flip_camera_android),
            onPressed: () => cameraController.switchCamera(),
          ),
        ],
      ),
      body: Stack(
        children: [
          MobileScanner(
            controller: cameraController,
            onDetect: (capture) async {
              if (isDetected) return;
              isDetected = true;

              final barcode = capture.barcodes.first.rawValue ?? '';
              setState(() => scannedUSN = barcode);

              await markAttendance(barcode);
              cameraController.stop();
            },
          ),
          if (isLoading)
            const Center(child: CircularProgressIndicator()),
          if (scannedUSN.isNotEmpty)
            Align(
              alignment: Alignment.bottomCenter,
              child: Container(
                color: Colors.black54,
                padding: const EdgeInsets.all(12),
                child: Text(
                  'Scanned: $scannedUSN',
                  style: const TextStyle(color: Colors.white, fontSize: 16),
                ),
              ),
            ),
        ],
      ),
    );
  }
}
