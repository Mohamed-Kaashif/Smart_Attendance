import 'package:supabase_flutter/supabase_flutter.dart';

class SupabaseService {
  final SupabaseClient client = Supabase.instance.client;

  // Insert attendance record
  Future<void> markAttendance(String studentId) async {
    final now = DateTime.now();
    await client.from('attendance').insert({
      'student_id': studentId,
      'date': now.toIso8601String(),
      'status': 'Present',
    });
  }

  // Fetch attendance data
  Future<List<Map<String, dynamic>>> fetchAttendance() async {
    final response = await client
        .from('attendance')
        .select()
        .order('date', ascending: false);
    return List<Map<String, dynamic>>.from(response);
  }
}
