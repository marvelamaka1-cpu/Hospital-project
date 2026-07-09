import json
import urllib.parse
from http.server import HTTPServer, SimpleHTTPRequestHandler
from Main_2 import Hospital, Patient, EmergencyPatient, Doctor, Nurse, Bed, Bill, Prescription, Consultation
from Hospital_Analytics import HospitalAnalytics

# Initialize Hospital
hospital = Hospital("Aba Specialist Hospital", 30)

# Add default doctors
doctor1 = Doctor(1, "Dr. Okoro", "Cardiology")
doctor2 = Doctor(2, "Dr. Obi", "General Medicine")
hospital.add_doctor(doctor1)
hospital.add_doctor(doctor2)

# Add default nurses
nurse1 = Nurse(101, "Nurse Chioma")
nurse2 = Nurse(102, "Nurse Amina")
hospital.add_nurse(nurse1)
hospital.add_nurse(nurse2)

class HospitalAPIHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        if self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()

            # Construct status JSON
            patients_data = []
            for p in hospital.patients:
                p_type = "Emergency" if isinstance(p, EmergencyPatient) else "Normal"
                consultations = []
                for c in p.consultations:
                    consultations.append({
                        "doctor": c.doctor.name,
                        "diagnosis": c.diagnosis,
                        "notes": c.notes,
                        "date": c.date.strftime('%Y-%m-%d %H:%M:%S')
                    })
                prescriptions = []
                for pr in p.prescriptions:
                    prescriptions.append({
                        "medication": pr.medication
                    })
                
                # Charges
                charges = [{"description": desc, "amount": amt} for desc, amt in p.bill.charges]

                patients_data.append({
                    "patient_id": p.patient_id,
                    "name": p.name,
                    "age": p.age,
                    "diagnosis": p.diagnosis,
                    "priority": p.priority,
                    "bed": p.bed.bed_number if p.bed else None,
                    "ward": p.ward,
                    "current_status": p.current_status,
                    "type": p_type,
                    "urgency_level": getattr(p, 'urgency_level', None),
                    "bill_total": p.bill.total(),
                    "charges": charges,
                    "consultations": consultations,
                    "prescriptions": prescriptions
                })

            # Beds
            beds_data = []
            for b in hospital.beds:
                beds_data.append({
                    "bed_number": b.bed_number,
                    "ward": b.ward,
                    "occupied": b.occupied,
                    "patient_name": b.patient.name if b.occupied and b.patient else None,
                    "patient_id": b.patient.patient_id if b.occupied and b.patient else None
                })

            # Triage Queue
            queue_data = []
            for p in hospital.triage_queue():
                queue_data.append({
                    "patient_id": p.patient_id,
                    "name": p.name,
                    "age": p.age,
                    "diagnosis": p.diagnosis,
                    "urgency_level": p.urgency_level
                })

            # Doctors
            doctors_data = []
            for d in hospital.doctors:
                doctors_data.append({
                    "staff_id": d.staff_id,
                    "name": d.name,
                    "specialization": d.specialization
                })

            # Nurses
            nurses_data = []
            for n in hospital.nurses:
                nurses_data.append({
                    "staff_id": n.staff_id,
                    "name": n.name
                })

            response = {
                "hospital_name": hospital.hospital_name,
                "patients": patients_data,
                "beds": beds_data,
                "triage_queue": queue_data,
                "doctors": doctors_data,
                "nurses": nurses_data,
                "total_revenue": hospital.total_revenue()
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))

        elif self.path == '/api/analytics':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()

            analytics = HospitalAnalytics(hospital)
            # Generate charts (headless mode handles saving quietly)
            analytics.diagnosis_chart()
            analytics.ward_chart()
            analytics.patient_type_chart()
            analytics.age_distribution()
            analytics.bed_occupancy_chart()

            stats = analytics.summary_statistics()

            self.wfile.write(json.dumps({
                "status": "success",
                "stats": stats
            }).encode('utf-8'))

        else:
            # Serve static files (index.html, index.css, app.js)
            super().do_GET()

    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8')) if post_data else {}

            if self.path == '/api/admit_normal':
                patient_id = int(data['patient_id'])
                if any(p.patient_id == patient_id for p in hospital.patients):
                    raise Exception(f"Patient ID {patient_id} already exists.")
                patient = Patient(patient_id, data['name'], int(data['age']), data['diagnosis'])
                hospital.admit_patient(patient)
                self.send_json_response({"status": "success", "message": f"Patient {patient.name} admitted successfully."})

            elif self.path == '/api/admit_emergency':
                patient_id = int(data['patient_id'])
                if any(p.patient_id == patient_id for p in hospital.patients):
                    raise Exception(f"Patient ID {patient_id} already exists.")
                patient = EmergencyPatient(patient_id, data['name'], int(data['age']), data['diagnosis'], int(data['urgency_level']))
                hospital.admit_patient(patient)
                self.send_json_response({"status": "success", "message": f"Emergency Patient {patient.name} admitted successfully."})

            elif self.path == '/api/discharge':
                patient_id = int(data['patient_id'])
                hospital.discharge_patient(patient_id)
                self.send_json_response({"status": "success", "message": f"Patient ID {patient_id} discharged successfully."})

            elif self.path == '/api/add_doctor':
                staff_id = int(data['staff_id'])
                if any(d.staff_id == staff_id for d in hospital.doctors):
                    raise Exception(f"Doctor ID {staff_id} already exists.")
                doctor = Doctor(staff_id, data['name'], data['specialization'])
                hospital.add_doctor(doctor)
                self.send_json_response({"status": "success", "message": f"Doctor {doctor.name} added successfully."})

            elif self.path == '/api/add_nurse':
                staff_id = int(data['staff_id'])
                if any(n.staff_id == staff_id for n in hospital.nurses):
                    raise Exception(f"Nurse ID {staff_id} already exists.")
                nurse = Nurse(staff_id, data['name'])
                hospital.add_nurse(nurse)
                self.send_json_response({"status": "success", "message": f"Nurse {nurse.name} added successfully."})

            elif self.path == '/api/consult':
                doctor_id = int(data['doctor_id'])
                patient_id = int(data['patient_id'])
                diagnosis = data['diagnosis']
                notes = data['notes']

                doctor = next((d for d in hospital.doctors if d.staff_id == doctor_id), None)
                if not doctor:
                    raise Exception(f"Doctor ID {doctor_id} not found.")
                patient = hospital.find_patient(patient_id)
                doctor.consult(patient, diagnosis, notes)
                self.send_json_response({"status": "success", "message": f"Consultation recorded for {patient.name} by {doctor.name}."})

            elif self.path == '/api/prescribe':
                doctor_id = int(data['doctor_id'])
                patient_id = int(data['patient_id'])
                medication = data['medication']

                doctor = next((d for d in hospital.doctors if d.staff_id == doctor_id), None)
                if not doctor:
                    raise Exception(f"Doctor ID {doctor_id} not found.")
                patient = hospital.find_patient(patient_id)
                doctor.issue_prescription(patient, medication)
                self.send_json_response({"status": "success", "message": f"Prescription {medication} issued for {patient.name} by {doctor.name}."})

            elif self.path == '/api/save':
                hospital.save_to_csv()
                self.send_json_response({"status": "success", "message": "Patients saved to CSV successfully."})

            elif self.path == '/api/load':
                hospital.load_from_csv()
                self.send_json_response({"status": "success", "message": "Patients loaded from CSV successfully."})

            else:
                self.send_error(404, "API endpoint not found")

        except Exception as e:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))

    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

def run(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, HospitalAPIHandler)
    print(f"Starting server on port {port}...")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
