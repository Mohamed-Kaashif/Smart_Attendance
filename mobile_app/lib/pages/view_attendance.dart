import 'package:flutter/material.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

class ViewAttendance extends StatefulWidget {
  const ViewAttendance({Key? key}) : super(key: key);

  @override
  State<ViewAttendance> createState() => _ViewAttendanceState();
}

class _ViewAttendanceState extends State<ViewAttendance> {
  final supabase = Supabase.instance.client;
  List<dynamic> attendanceList = [];

  Future<void> fetchAttendance() async {
    final response = await supabase
        .from('attendance')
        .select()
        .order('timestamp', ascending: false);

    setState(() {
      attendanceList = response;
    });
  }

  @override
  void initState() {
    super.initState();
    fetchAttendance();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('View Attendance')),
      body: RefreshIndicator(
        onRefresh: fetchAttendance,
        child: attendanceList.isEmpty
            ? const Center(child: Text('No attendance records found.'))
            : ListView.builder(
                itemCount: attendanceList.length,
                itemBuilder: (context, index) {
                  final item = attendanceList[index];
                  return ListTile(
                    title: Text(item['usn']),
                    subtitle: Text(item['timestamp']),
                    trailing: Text(item['status']),
                  );
                },
              ),
      ),
    );
  }
}
