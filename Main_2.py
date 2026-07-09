# ======================================================
# IMPORTS
# ======================================================
from menu import display_menu
from auth import Authentication
# Used for preserving original function metadata in decorators
from functools import wraps

# Used for recording consultation timestamps
from datetime import datetime

# Used for creating the bed assignment context manager
from contextlib import contextmanager

# Used for saving and loading data
import os
import csv
from matplotlib.pylab import choice
import pandas as pd
from Hospital_Analytics import HospitalAnalytics
import auth


# ======================================================
# HELPER FUNCTIONS
# ======================================================

def _parse_int(val, default=0):
    """Safely converts a value to an int, handling empty strings and decimals."""
    try:
        if val is None or val == "":
            return default
        return int(float(val))
    except (ValueError, TypeError):
        return default


# ======================================================
# CUSTOM EXCEPTIONS
# ======================================================

# Base exception class
class HospitalError(Exception):
    pass


# Raised when all beds are occupied
class NoBedAvailableError(HospitalError):
    pass


# Raised when patient cannot be found
class PatientNotFoundError(HospitalError):
    pass


# Raised when an unauthorized action is attempted
class UnauthorizedActionError(HospitalError):
    pass


# ======================================================
# DECORATOR WITH ARGUMENTS
# ======================================================

def requires_role(required_role):
    """
    Restricts a method to a particular staff role.
    Example:
    @requires_role("Doctor")
    """

    def decorator(func):

        @wraps(func)
        def wrapper(self, *args, **kwargs):

            # Check staff role
            if self.role != required_role:

                raise PermissionError(
                    f"Only {required_role}s can perform this action."
                )

            # Execute original method
            return func(self, *args, **kwargs)

        return wrapper

    return decorator

# ======================================================
# PATIENT CLASS
# ======================================================

class Patient:
    """
    Base class for all patients.
    """

    def __init__(self, patient_id, name, age, diagnosis):

        # Unique patient ID
        self.patient_id = patient_id

        # Patient name
        self.name = name

        # Patient age
        self.age = age

        # Diagnosis
        self.diagnosis = diagnosis

        # Normal patients have lower priority
        self.priority = 0
        
        # Current patient status
        self.current_status = "admitted"

        # Patient initially has no bed
        self.bed = None
        
        # Patient initially has no ward
        self.ward = None

        # Store medical records privately
        self._medical_records = []

        # List of consultations
        self.consultations = []

        # List of prescriptions
        self.prescriptions = []

        # Bill object will be attached later
        self.bill = Bill()


    # ======================================================
    # PROPERTY (ENCAPSULATION)
    # ======================================================

    @property
    def medical_records(self):
        """
        Getter for medical records.
        """
        return self._medical_records


    @medical_records.setter
    def medical_records(self, records):
        """
        Setter for medical records.
        """

        # Ensure records is a list
        if not isinstance(records, list):

            raise TypeError(
                "Medical records must be a list."
            )

        self._medical_records = records


    # ======================================================
    # POLYMORPHIC METHOD
    # ======================================================

    def treat(self):

        print(
            f"{self.name} receives standard treatment."
        )


    # ======================================================
    # DUNDER METHOD FOR PRINTING
    # ======================================================

    def __str__(self):

        return (
            f"Patient("
            f"ID={self.patient_id}, "
            f"Name={self.name}, "
            f"Age={self.age}, "
            f"Diagnosis={self.diagnosis}"
            f")"
        )


    # ======================================================
    # DUNDER METHOD FOR SORTING
    # ======================================================

    def __lt__(self, other):
        """
        Enables sorting by priority.
        """
        return self.priority < other.priority


# ======================================================
# EXPORT PATIENT DATA
# ======================================================

    def to_dict(self):
        """
        Convert patient object into a dictionary for CSV export.
        """

        return {
            "Patient ID": self.patient_id,
            "Name": self.name,
            "Age": self.age,
            "Diagnosis": self.diagnosis,
            "Urgency": 0,
            "Current Status": self.current_status,
            "Assigned Bed": self.bed.bed_number if self.bed else None,
            "Ward": self.ward,
            "Patient Type": "Normal"
        }



# ======================================================
# EMERGENCY PATIENT
# ======================================================

class EmergencyPatient(Patient):
    """
    Inherits from Patient.
    """

    def __init__(
            self,
            patient_id,
            name,
            age,
            diagnosis,
            urgency_level):

        # Initialize parent class
        super().__init__(
            patient_id,
            name,
            age,
            diagnosis
        )

        # Emergency level
        self.urgency_level = urgency_level

        # Higher urgency means higher priority
        self.priority = urgency_level


    # Override treatment protocol
    def treat(self):

        print(
            f"{self.name} receives IMMEDIATE emergency treatment."
        )


    # Override display
    def __str__(self):

        return (
            f"EmergencyPatient("
            f"ID={self.patient_id}, "
            f"Name={self.name}, "
            f"Age={self.age}, "
            f"Diagnosis={self.diagnosis}, "
            f"Urgency={self.urgency_level}"
            f")"
        )
        
    def to_dict(self):
        data = super().to_dict()

        data["Patient Type"] = "Emergency"
        data["Urgency"] = self.urgency_level

        return data


# ======================================================
# CHILD PATIENT
# ======================================================

class ChildPatient(Patient):
    """
    Specialized patient class for children.
    """

    def __init__(
            self,
            patient_id,
            name,
            age,
            diagnosis):

        # Call parent constructor
        super().__init__(
            patient_id,
            name,
            age,
            diagnosis
        )


    # Override treatment
    def treat(self):

        print(
            f"{self.name} receives pediatric treatment."
        )


# ======================================================
# SENIOR PATIENT
# ======================================================

class SeniorPatient(Patient):
    """
    Specialized patient class for elderly patients.
    """

    def __init__(
            self,
            patient_id,
            name,
            age,
            diagnosis):

        # Initialize parent constructor
        super().__init__(
            patient_id,
            name,
            age,
            diagnosis
        )


    # Override treatment
    def treat(self):

        print(
            f"{self.name} receives geriatric care."
        )
        
# ======================================================
# BED CLASS
# ======================================================

class Bed:
    """
    Represents a hospital bed.
    """

    def __init__(self, bed_number, ward):

        # Unique bed number
        self.bed_number = bed_number
        self.ward = ward

        # Initially bed is empty
        self.occupied = False

        # No patient assigned yet
        self.patient = None


    def occupy(self, patient):
        """
        Assign a patient to this bed.
        """

        # Prevent assigning an occupied bed
        if self.occupied:

            raise Exception(
                f"Bed {self.bed_number} is already occupied."
            )

        # Mark bed as occupied
        self.occupied = True

        # Save patient inside bed
        self.patient = patient

        # Save bed inside patient
        patient.bed = self


    def free(self):
        """
        Release the bed.
        """

        # Remove reference from patient
        if self.patient:

            self.patient.bed = None

        # Remove patient
        self.patient = None

        # Mark bed as free
        self.occupied = False


    def __str__(self):

        if self.occupied:

            return (
            f"Bed {self.bed_number} "
            f"({self.ward}) "
            f"(Occupied by {self.patient.name})"
          )

        return (
        f"Bed {self.bed_number} "
        f"({self.ward}) "
        f"(Available)"
    )


# ======================================================
# BILL CLASS
# ======================================================

from datetime import datetime

class Bill:
    """
    Stores all charges for a patient.
    """

    def __init__(self):

        self.charges = []
        self.created_at = datetime.now()

        # Unique bill number
        self.bill_number = None
    def add_charge(self, description, amount):

        charge = {
            "description": description,
            "amount": float(amount),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        # Store in memory only
        self.charges.append(charge)

        return charge

    def add_charge(self, description, amount):

        charge = {
            "description": description,
            "amount": float(amount),
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        self.charges.append(charge)

        return charge
    def total(self):

        return sum(
            charge["amount"]
            for charge in self.charges
        )

    def print_bill(self, patient):

        print("\n" + "=" * 50)
        print("         ABA SPECIALIST HOSPITAL")
        print("=" * 50)

        print(f"Bill Number  : {self.bill_number}")
        print(f"Patient Name : {patient.name}")
        print(f"Patient ID   : {patient.patient_id}")
        print(f"Diagnosis    : {patient.diagnosis}")
        print(f"Ward         : {patient.ward}")
        print(f"Status       : {patient.current_status.title()}")
        print(f"Generated On : {self.created_at.strftime('%Y-%m-%d %H:%M')}")

        print("-" * 50)
        print(f"{'ITEM':30}{'AMOUNT (₦)':>20}")
        print("-" * 50)

        for charge in self.charges:
            print(
                f"{charge['description']:30}"
                f"{charge['amount']:>20,.2f}"
            )

        print("-" * 50)
        print(f"{'TOTAL':30}{self.total():>20,.2f}")
        print("=" * 50)

# ======================================================
# PRESCRIPTION CLASS
# ======================================================

class Prescription:
    """
    Represents medication prescribed to a patient.
    """

    def __init__(self, patient, medication):

        # Patient receiving medication
        self.patient = patient

        # Medication prescribed
        self.medication = medication


    def __str__(self):

        return (
            f"Prescription("
            f"{self.patient.name}: "
            f"{self.medication})"
        )


# ======================================================
# CONSULTATION CLASS
# ======================================================

class Consultation:
    """
    Represents one doctor-patient consultation.
    """

    def __init__(
            self,
            doctor,
            patient,
            diagnosis,
            notes):

        # Doctor performing consultation
        self.doctor = doctor

        # Patient being consulted
        self.patient = patient

        # Diagnosis made
        self.diagnosis = diagnosis

        # Doctor notes
        self.notes = notes

        # Record date and time
        self.date = datetime.now()


    def __str__(self):

        return (
            f"Consultation("
            f"Doctor={self.doctor.name}, "
            f"Patient={self.patient.name}, "
            f"Diagnosis={self.diagnosis}, "
            f"Date={self.date.strftime('%Y-%m-%d %H:%M:%S')}"
            f")"
        )


# ======================================================
# CONTEXT MANAGER
# ======================================================

@contextmanager
def bed_assignment(bed, patient):
    """
    Temporarily assign a bed and guarantee
    that it is released even if an error occurs.
    """

    print(
        f"Assigning {patient.name} "
        f"to Bed {bed.bed_number}"
    )

    # Occupy the bed
    bed.occupy(patient)

    try:

        # Yield control to the with-block
        yield

    finally:

        # This always runs
        print(
            f"Releasing Bed {bed.bed_number}"
        )

        # Free the bed
        bed.free()
        
# ======================================================
# STAFF CLASS
# ======================================================

class Staff:
    """
    Parent class for all hospital staff.
    Doctor and Nurse inherit from this class.
    """

    def __init__(self, staff_id, name):

        # Unique staff ID
        self.staff_id = staff_id

        # Staff name
        self.name = name

        # Automatically set role based on class name
        # Example: Doctor, Nurse
        self.role = self.__class__.__name__


    def __str__(self):

        return (
            f"{self.role}("
            f"ID={self.staff_id}, "
            f"Name={self.name})"
        )


# ======================================================
# DOCTOR CLASS
# ======================================================

class Doctor(Staff):
    """
    Doctor inherits from Staff.
    Doctors can consult and prescribe medication.
    """

    def __init__(
            self,
            staff_id,
            name,
            specialization):

        # Initialize Staff class
        super().__init__(
            staff_id,
            name
        )

        # Doctor specialty
        self.specialization = specialization

        # Store prescriptions issued
        self.prescriptions = []


    # ==================================================
    # CONSULT PATIENT
    # ==================================================

    def consult(
            self,
            patient,
            diagnosis,
            notes):
        """
        Conduct a consultation.
        """

        # Create consultation object
        consultation = Consultation(
            self,
            patient,
            diagnosis,
            notes
        )

        # Save consultation in patient history
        patient.consultations.append(
            consultation
        )

        # Add consultation fee to bill
        patient.bill.add_charge(
            "Consultation Fee",
            5000
        )

        # Print confirmation
        print(
            f"Dr. {self.name} consulted "
            f"{patient.name}"
        )

        # Return consultation object
        return consultation


    # ==================================================
    # ISSUE PRESCRIPTION
    # ==================================================

    @requires_role("Doctor")
    def issue_prescription(
            self,
            patient,
            medication):
        """
        Prescribe medication to a patient.
        """

        # Create prescription object
        prescription = Prescription(
            patient,
            medication
        )

        # Save prescription in doctor's history
        self.prescriptions.append(
            prescription
        )

        # Save prescription in patient's history
        patient.prescriptions.append(
            prescription
        )

        # Print confirmation
        print(
            f"Dr. {self.name} prescribed "
            f"{medication} to {patient.name}"
        )

        # Return prescription object
        return prescription


    def __str__(self):

        return (
            f"Doctor("
            f"ID={self.staff_id}, "
            f"Name={self.name}, "
            f"Specialization={self.specialization}"
            f")"
        )


# ======================================================
# NURSE CLASS
# ======================================================

class Nurse(Staff):
    """
    Nurse inherits from Staff.
    Nurses cannot prescribe medication.
    """

    def __init__(self, staff_id,name):

        # Initialize parent class
        super().__init__(staff_id, name)


    def assist_patient(self, patient):
        """
        Assist a patient.
        """

        print( f"Nurse {self.name} is assisting "f"{patient.name}")
    def __str__(self):

        return (f"Nurse("f"ID={self.staff_id}, "f"Name={self.name}"f")")
    
# ======================================================
# HOSPITAL CLASS
# ======================================================

class Hospital:
    """
    Main class that manages patients, beds,
    doctors and nurses.
    """

    def __init__(self, hospital_name, number_of_beds):

        # Store hospital name
        self.hospital_name = hospital_name

        # List of admitted patients
        self.patients = []

        # List of doctors
        self.doctors = []

        # List of nurses
        self.nurses = []

        # List of beds
        self.beds = []

        # Create beds automatically
        # Create beds automatically and assign wards
        for bed_number in range(1, number_of_beds + 1):

            if bed_number <= 8:
                ward = "Emergency"

            elif bed_number <= 22:
                ward = "General"

            else:
                ward = "ICU"

            self.beds.append(Bed(bed_number, ward))
            
    # ==================================================
    # GENERATE NEXT PATIENT ID
    # ==================================================

    def generate_patient_id(self):

        if not self.patients:
            return 1

        return max(
            patient.patient_id
            for patient in self.patients
        ) + 1
        
    # ==================================================
    # CHECK FOR DUPLICATE PATIENT
    # ==================================================

    def patient_exists(self, name, age):

        for patient in self.patients:

            if (
                patient.name.strip().lower() == name.strip().lower()
                and patient.age == age
            ):
                return patient

        return None

    # ==================================================
    # ADD DOCTOR
    # ==================================================

    def add_doctor(self, doctor):

        # Add doctor to doctor list
        self.doctors.append(doctor)


    # ==================================================
    # ADD NURSE
    # ==================================================

    def add_nurse(self, nurse):

        # Add nurse to nurse list
        self.nurses.append(nurse)


    # ==================================================
    # FIND AVAILABLE BED
    # ==================================================

    def find_available_bed(self, ward=None):
        """
        Find the first available bed.

        If a ward is provided, search only that ward.
        """

        for bed in self.beds:

            # Skip beds in other wards
            if ward is not None and bed.ward != ward:
                continue

            # Return the first free bed
            if not bed.occupied:
                return bed

        return None
    
# ==================================================
# ASSIGN WARD
# ==================================================

    def assign_ward(self, patient):
        """
        Assign a ward based on diagnosis.
        """

        diagnosis = patient.diagnosis.lower()

        if diagnosis in [
            "stroke",
            "heart attack",
            "cardiac arrest"
        ]:
            patient.ward = "ICU"

        elif diagnosis in [
            "road accident",
            "burn injury",
            "severe trauma",
            "internal bleeding"
        ]:
            patient.ward = "Emergency"

        else:
            patient.ward = "General"


    # ==================================================
    # ADMIT PATIENT
    # ==================================================

    def admit_patient(self, patient, announce=True):
        # Prevent duplicate patient IDs
        for existing_patient in self.patients:
            if existing_patient.patient_id == patient.patient_id:
                raise ValueError(
                    f"Patient ID {patient.patient_id} already exists."
                )

        # Assign ward based on diagnosis
        self.assign_ward(patient)

        # Search for an available bed in that ward
        available_bed = self.find_available_bed(patient.ward)

        # No bed available
        if available_bed is None:
            raise NoBedAvailableError(
                f"No available bed in the {patient.ward} ward."
            )

        # Assign patient to bed
        available_bed.occupy(patient)
        # Generate Bill Number
        patient.bill.bill_number = (
            f"HSP-{datetime.now().strftime('%Y%m%d')}-{patient.patient_id:04}"
        )
        
        patient.bill.add_charge(       
            "Registration Fee",
            1000
        )

        patient.bill.add_charge(
            "Admission Fee",
            2000
        )

        # Add patient to hospital records
        self.patients.append(patient)

        # Display confirmation
        # Display confirmation
        if announce:

            print("\n" + "=" * 45)
            print("Patient Admitted Successfully")
            print("=" * 45)

            print(f"Patient ID : {patient.patient_id}")
            print(f"Name       : {patient.name}")
            print(f"Ward       : {patient.ward}")
            print(f"Bed        : {available_bed.bed_number}")
            print(f"Bill No.   : {patient.bill.bill_number}")

            print("=" * 45)
        
    

    # ==================================================
    # FIND PATIENT BY ID
    # ==================================================

    def find_patient(self, patient_id):

        # Search through all patients
        for patient in self.patients:

            # Match patient ID
            if patient.patient_id == patient_id:

                return patient

        # If patient doesn't exist
        raise PatientNotFoundError(
            f"Patient ID {patient_id} not found."
        )
        
# ==================================================
# FIND PATIENT BY NAME
# ==================================================

    def find_patient_by_name(self, name):
        """
        Search for a patient by name.
        """

        for patient in self.patients:

            if patient.name.lower() == name.lower():

                return patient

        raise PatientNotFoundError(
            f"Patient '{name}' not found."
        )


    # ==================================================
    # DISCHARGE PATIENT
    # ==================================================

    def discharge_patient(self, patient_id):

        # Locate patient
        patient = self.find_patient(patient_id)

        # Free patient's bed
        if patient.bed:

            patient.bed.free()

        # Remove patient from records
        self.patients.remove(patient)

        # Confirmation message
        print(
            f"{patient.name} has been discharged."
        )


    # ==================================================
    # SHOW PATIENTS
    # ==================================================

    def show_patients(self):

        # No patients
        if len(self.patients) == 0:

            print("No patients admitted.")

            return

        # Print each patient
        for patient in self.patients:

            print(patient)


    # ==================================================
    # SHOW BEDS
    # ==================================================

    def show_beds(self):

        # Display each bed
        for bed in self.beds:

            print(bed)


    # ==================================================
    # TRIAGE QUEUE GENERATOR
    # ==================================================

    def triage_queue(self):
        """
        Yield emergency patients one at a time,
        sorted by urgency level.

        A generator is used because it returns
        patients one-by-one instead of creating
        one huge list in memory.

        In a city-wide hospital network with
        millions of patients this becomes much
        more memory efficient.
        """

        # Create list of emergency patients only
        emergency_patients = []

        # Loop through all admitted patients
        for patient in self.patients:

            # Select emergency patients only
            if isinstance(patient, EmergencyPatient):

                emergency_patients.append(patient)

        # Sort by urgency level
        emergency_patients.sort(

            key=lambda patient:
            patient.urgency_level,

            reverse=True
        )

        # Yield one patient at a time
        for patient in emergency_patients:

            yield patient


    # ==================================================
    # TOTAL REVENUE
    # ==================================================

    def total_revenue(self):

        # Start revenue at zero
        revenue = 0

        # Loop through all patients
        for patient in self.patients:

            # Add each patient's bill
            revenue += patient.bill.total()

        # Return total
        return revenue


    # ==================================================
    # SHOW DOCTORS
    # ==================================================

    def show_doctors(self):

        # Display all doctors
        for doctor in self.doctors:

            print(doctor)


    # ==================================================
    # SHOW NURSES
    # ==================================================

    def show_nurses(self):

        # Display all nurses
        for nurse in self.nurses:

            print(nurse)

    # ==================================================
    # SAVE PATIENTS TO CSV
    # ==================================================
             
    def save_to_csv(self, filename="patients.csv"):
        """
        Save patient records to a CSV file.
        """

        # Open CSV file in write mode
        with open(
            filename,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            # Create CSV writer
            writer = csv.writer(file)

            # Write column headings in Title Case to match Analytics script
            writer.writerow([
                "Patient ID",
                "Name",
                "Age",
                "Diagnosis",
                "Patient Type",
                "Urgency"
            ])

            # Save each patient
            for patient in self.patients:

                # Check if patient is emergency patient
                if isinstance(patient, EmergencyPatient):

                    patient_type = "Emergency"
                    urgency_level = patient.urgency_level

                else:

                    patient_type = "Normal"
                    urgency_level = ""

                # Write patient record
                writer.writerow([
                    patient.patient_id,
                    patient.name,
                    patient.age,
                    patient.diagnosis,
                    patient_type,
                    urgency_level
                ])

        # This runs AFTER the file is safely closed
        print(f"Patients saved successfully to {filename}")

    # ==================================================
    # LOAD PATIENTS FROM CSV
    # ==================================================

    def load_from_csv(self, filename="patients.csv"):
        """
        Load patient records from a CSV file.
        """

        try:

            # Open CSV file
            with open(
                filename,
                "r",
                newline="",
                encoding="utf-8"
            ) as file:

                # Create DictReader
                reader = csv.DictReader(file)

                # Clear existing patient list
                self.patients.clear()

                # Free all beds first
                for bed in self.beds:

                    if bed.occupied:
                        bed.free()

                # Read each row using Title Case columns
                for row in reader:

                    # Determine patient type
                    if row.get("Patient Type") == "Emergency":

                        # Safely parse numeric fields
                        patient = EmergencyPatient(
                            _parse_int(row.get("Patient ID")),
                            row.get("Name", "Unknown"),
                            _parse_int(row.get("Age")),
                            row.get("Diagnosis", "Unknown"),
                            _parse_int(row.get("Urgency"))
                        )

                    else:

                        patient = Patient(
                            _parse_int(row.get("Patient ID")),
                            row.get("Name", "Unknown"),
                            _parse_int(row.get("Age")),
                            row.get("Diagnosis", "Unknown")
                        )

                    # Admit patient
                    self.admit_patient(patient, announce=False)

            print(
                f"Patients loaded successfully from {filename}"
            )

        except FileNotFoundError:

            print(
                f"{filename} does not exist."
            )
            
           

            
# ==================================================
# DISPLAY MENU
# ==================================================


# ==================================================
# ADMIT NORMAL PATIENT
# ==================================================

def admit_patient_menu(hospital):

    try:
        patient_id = hospital.generate_patient_id()

        print(f"\nGenerated Patient ID: {patient_id}")
        name = input("Patient Name: ")
        age = int(input("Age: "))
        if age <= 0:
            raise ValueError(
                "Age must be greater than zero."
            )
        diagnosis = input("Diagnosis: ")

        existing_patient = hospital.patient_exists(
            name,
            age
        )

        if existing_patient:

            print("\n" + "=" * 45)
            print(" POSSIBLE DUPLICATE PATIENT FOUND")
            print("=" * 45)

            print(f"Patient ID : {existing_patient.patient_id}")
            print(f"Name       : {existing_patient.name}")
            print(f"Age        : {existing_patient.age}")
            print(f"Ward       : {existing_patient.ward}")

            choice = input(
                "\nContinue admission? (Y/N): "
            ).strip().upper()

            if choice != "Y":

                print("\nAdmission cancelled.")

                return

        patient = Patient(
            patient_id,
            name,
            age,
            diagnosis
        )

        hospital.admit_patient(patient)
        hospital.save_to_csv("Hospital_patient.csv") # FIXED: Added CSV save
    except ValueError as e:
        print(f"\nERROR: {e}")
            
# ==================================================
# ADMIT EMERGENCY PATIENT
# ==================================================

def admit_emergency_patient_menu(hospital):

        try:
            patient_id = hospital.generate_patient_id()
            print(f"\nGenerated Patient ID: {patient_id}")
            name = input("Patient Name: ")
            if not name.strip():
                raise ValueError(
                    "Patient name cannot be empty."
                )
            age = int(input("Age: "))
            diagnosis = input("Diagnosis: ")
            if not diagnosis.strip():
                raise ValueError(
                    "Diagnosis cannot be empty."
                )
            urgency = int(input("Urgency Level (1-5): "))
            if urgency < 1 or urgency > 5:
                raise ValueError(
                    "Urgency must be between 1 and 5."
                )

            patient = EmergencyPatient(
                patient_id,
                name,
                age,
                diagnosis,
                urgency
            )

            hospital.admit_patient(patient)
            hospital.save_to_csv("Hospital_patient.csv")
            print(patient.to_dict())
        except ValueError as e:
            print(f"\nERROR: {e}")
    
# ==================================================
# SEARCH PATIENT
# ==================================================

def search_patient_menu(hospital):

    print("\n===== SEARCH PATIENT =====")
    print("1. Search by ID")
    print("2. Search by Name")

    choice = input("Choose an option: ").strip()

    try:

        if choice == "1":

            patient_id = int(input("Enter Patient ID: "))
            patient = hospital.find_patient(patient_id)

        elif choice == "2":

            name = input("Enter Patient Name: ").strip()
            patient = hospital.find_patient_by_name(name)

        else:

            print("Invalid option.")
            return

        print("\nPatient Found:")
        print(patient)

    except ValueError:
        print("\nERROR: Patient ID must be a number.")

    except PatientNotFoundError as e:
        print(f"\nERROR: {e}")
    
# ==================================================
# DISCHARGE PATIENT
# ==================================================

def discharge_patient_menu(hospital):

    try:
        patient_id = int(input("Patient ID: "))
        hospital.discharge_patient(patient_id)
        hospital.save_to_csv("Hospital_patient.csv")
    except ValueError:
        print("\nERROR: Patient ID must be a number.")
    except PatientNotFoundError as e:
        print(f"\nERROR: {e}")

# ==================================================
# SHOW TRIAGE QUEUE
# ==================================================

def emergency_queue_menu(hospital):

    print("\nEmergency Queue")

    for patient in hospital.triage_queue():
        print(patient)
        
# ==================================================
# CONSULTATION
# ==================================================

def consultation_menu(hospital):

    try:
        doctor_id = int(input("Doctor ID: "))
        patient_id = int(input("Patient ID: "))
        diagnosis = input("Diagnosis: ")
        notes = input("Notes: ")

        doctor = next((d for d in hospital.doctors if d.staff_id == doctor_id), None)
        if not doctor:
            print(f"\nERROR: Doctor with ID {doctor_id} not found.")
            return

        patient = hospital.find_patient(patient_id)
        doctor.consult(patient, diagnosis, notes)
    except ValueError:
        print("\nERROR: IDs must be numbers.")
    except PatientNotFoundError as e:
        print(f"\nERROR: {e}")

# ==================================================
# ISSUE PRESCRIPTION
# ==================================================

def prescription_menu(hospital):

    try:
        doctor_id = int(input("Doctor ID: "))
        patient_id = int(input("Patient ID: "))
        medication = input("Medication: ")

        doctor = next((d for d in hospital.doctors if d.staff_id == doctor_id), None)
        if not doctor:
            print(f"\nERROR: Doctor with ID {doctor_id} not found.")
            return

        patient = hospital.find_patient(patient_id)
        doctor.issue_prescription(patient, medication)
    except ValueError:
        print("\nERROR: IDs must be numbers.")
    except PatientNotFoundError as e:
        print(f"\nERROR: {e}")

#=======================================================
# ADD CHARGE
#=======================================================   
def add_charge_menu(hospital):

    try:

        patient_id = int(input("Patient ID: "))

        patient = hospital.find_patient(patient_id)

        print("\nSelect Charge Type")

        print("1. Laboratory Test")
        print("2. Medication")
        print("3. Surgery")
        print("4. X-Ray")
        print("5. Scan")
        print("6. Bed Fee")
        print("7. Other")

        choice = input("Choice: ")

        charge_types = {
            "1": "Laboratory Test",
            "2": "Medication",
            "3": "Surgery",
            "4": "X-Ray",
            "5": "Scan",
            "6": "Bed Fee",
            "7": "Other"
        }

        description = charge_types.get(choice)

        if description is None:

            print("Invalid choice.")
            return

        if description == "Other":

            description = input("Enter Description: ")

        amount = float(input("Amount (₦): "))

        if amount <= 0:

            raise ValueError(
                "Amount must be greater than zero."
            )

        patient.bill.add_charge(
            description,
            amount
        )
        
        

        print()

        print("=" * 40)
        print("Charge Added Successfully")
        print("=" * 40)

        print("Patient :", patient.name)
        print("Charge  :", description)
        print(f"Amount  : ₦{amount:,.2f}")

        print("=" * 40)
        
        choice = input(
            "\nWould you like to print the updated bill? (Y/N): "
        ).strip().upper()

        if choice == "Y":
            patient.bill.print_bill(patient)

    except ValueError:

        print("\nInvalid amount entered.")

    except PatientNotFoundError as e:

        print(e)
    
# ==================================================
# VIEW BILL
# ==================================================

def bill_menu(hospital):

    try:
        patient_id = int(input("Patient ID: "))
        patient = hospital.find_patient(patient_id)
        patient.bill.print_bill(patient)
    except ValueError:
        print("\nERROR: Patient ID must be a number.")
    except PatientNotFoundError as e:
        print(f"\nERROR: {e}")
    
# ==================================================
# REVENUE
# ==================================================

def revenue_menu(hospital):

    print(
        "\nTotal Revenue: ₦",
        hospital.total_revenue()
    )

#==================================================
# Analytics Menu
#==================================================  
def analytics_menu():
    """
    Display the analytics dashboard menu.
    """

    print("\n")
    print("=" * 50)
    print(" HOSPITAL ANALYTICS DASHBOARD ")
    print("=" * 50)

    print("1. Patients by Diagnosis")
    print("2. Patients by Ward")
    print("3. Emergency vs Normal Patients")
    print("4. Age Distribution")
    print("5. Bed Occupancy")
    print("6. Summary Statistics")
    print("7. Back")


def analytics_dashboard(hospital):

    analytics = HospitalAnalytics(hospital)
    
    print("Total Patients:", len(hospital.patients))
    print(analytics.create_dataframe())

    while True:

        analytics_menu()

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            analytics.diagnosis_chart()
            print("\n✓ Diagnosis chart saved to reports/diagnosis_chart.png")

        elif choice == "2":
            analytics.ward_chart()
            print("\n✓ Ward chart saved to reports/ward_chart.png")

        elif choice == "3":
            analytics.patient_type_chart()
            print("\n✓ Patient type chart saved to reports/patient_type_chart.png")

        elif choice == "4":
            analytics.age_distribution()
            print("\n✓ Age distribution chart saved to reports/age_distribution.png")

        elif choice == "5":
            analytics.bed_occupancy_chart()
            print("\n✓ Bed occupancy chart saved to reports/bed_occupancy.png")

        elif choice == "6":
            stats = analytics.summary_statistics()
            print("\n===== SUMMARY STATISTICS =====")
            for key, value in stats.items():
                print(f"{key}: {value}")

        elif choice == "7":
            break

        else:
            print("Invalid choice.")
    
# ==================================================
# MAIN FUNCTION
# ==================================================

def main():
    
    auth = Authentication()

    logged_in_user = auth.login()

    if logged_in_user is None:

        print("\nSystem locked.")

        return


    hospital = Hospital("Aba Specialist Hospital", 30)

    hospital.add_doctor(Doctor(1, "Dr. Okoro", "Cardiology"))
    hospital.add_doctor(Doctor(2, "Dr. Obi", "General Medicine"))

    print("\n" + "=" * 55)
    print("      ABA SPECIALIST HOSPITAL")
    print("      Emergency Triage System")
    print("=" * 55)

    # ==========================================
    # STARTUP MENU
    # ==========================================

    if os.path.exists("Hospital_patient.csv"):

        print("\nChoose how you would like to start:\n")

        print("1. Load Existing Patient Records")
        print("2. Start with an Empty Hospital")
        print("3. Load Sample Patients")

        choice = input("\nEnter choice: ").strip()

        if choice == "1":

            hospital.load_from_csv("Hospital_patient.csv")

            print("\n✓ Previous patient records loaded successfully.\n")

        elif choice == "2":

            print("\n✓ Empty hospital created.\n")

        elif choice == "3":

            seed_sample_patients(hospital)

            print("\n✓ Sample patients loaded.\n")

        else:

            print("\nInvalid choice.")
            print("Starting with an empty hospital.\n")

    else:

        print("\nNo patient records found.")

        seed_sample_patients(hospital)

        hospital.save_to_csv("Hospital_patient.csv")

        print("\n✓ Sample patients created.\n")
        # Added .strip() to handle accidental spaces typed by the user!
    while True:

        print("\n" + "=" * 60)
        print(f"Logged in as: {logged_in_user['role']}")
        print("=" * 60)

        display_menu(logged_in_user)

        choice = input("\nEnter choice: ").strip()

        if not auth.has_permission(logged_in_user, choice):

            print("\n Access Denied!")
            continue

        if choice == "1":
            admit_patient_menu(hospital)

        elif choice == "2":
            admit_emergency_patient_menu(hospital)

        elif choice == "3":
            hospital.show_patients()

        elif choice == "4":
            search_patient_menu(hospital)

        elif choice == "5":
            hospital.show_beds()

        elif choice == "6":
            discharge_patient_menu(hospital)

        elif choice == "7":
            emergency_queue_menu(hospital)

        elif choice == "8":
            consultation_menu(hospital)

        elif choice == "9":
            prescription_menu(hospital)

        elif choice == "10":
            add_charge_menu(hospital)

        elif choice == "11":
            bill_menu(hospital)

        elif choice == "12":
            revenue_menu(hospital)

        elif choice == "13":
            analytics = HospitalAnalytics(hospital)
            analytics.export_patients_csv("Hospital_patient.csv")

        elif choice == "14":
            analytics = HospitalAnalytics(hospital)
            df = analytics.load_patients_csv("Hospital_patient.csv")

            if df is not None:
                analytics.clean_data("Hospital_patient.csv")

        elif choice == "15":
            analytics_dashboard(hospital)

        elif choice == "16":

            hospital.save_to_csv("Hospital_patient.csv")

            print("\n✓ Patient records saved successfully.")
            
        elif choice == "17":

            print("\nLogging out...")

            return main()

        elif choice == "0":

            answer = input(
                "\nSave changes before exiting? (Y/N): "
            ).strip().upper()

            if answer == "Y":

                hospital.save_to_csv("Hospital_patient.csv")

                print("\n✓ Records saved successfully.")

            print("\nThank you for using ABA Specialist Hospital System.")

            break

        else:

            print("\nInvalid choice. Please try again.")

def seed_sample_patients(hospital):
    """
    Create sample patients for analytics.
    """

    sample_patients = [

        EmergencyPatient(1, "Chinedu Okafor", 45, "Stroke", 5),
        Patient(2, "Adaobi Nwosu", 28, "Malaria"),
        EmergencyPatient(3, "Emeka Eze", 62, "Heart Attack", 5),
        Patient(4, "Ngozi Obi", 16, "Typhoid"),
        Patient(5, "Kelechi Umeh", 37, "Ulcer"),
        EmergencyPatient(6, "Ifeanyi Okoro", 54, "Road Accident", 4),
        Patient(7, "Amaka Ndukwe", 23, "Malaria"),
        Patient(8, "Uche Nnamdi", 71, "Hypertension"),
        EmergencyPatient(9, "Chisom Eke", 31, "Burn Injury", 4),
        Patient(10, "Obinna Iroha", 12, "Asthma"),
        Patient(11, "Blessing Opara", 42, "Diabetes"),
        EmergencyPatient(12, "Kingsley Okeke", 67, "Cardiac Arrest", 5),
        Patient(13, "Vivian Nwankwo", 29, "Migraine"),
        Patient(14, "Somto Onuoha", 35, "Appendicitis"),
        EmergencyPatient(15, "Chukwuemeka Agu", 58, "Internal Bleeding", 5),
        Patient(16, "Mercy Eze", 19, "Malaria"),
        Patient(17, "David Onoh", 74, "Arthritis"),
        EmergencyPatient(18, "Kachi Ogbuehi", 48, "Severe Trauma", 4),
        Patient(19, "Precious Okafor", 8, "Pneumonia"),
        Patient(20, "Ijeoma Ubah", 51, "Peptic Ulcer")

    ]

    for patient in sample_patients:
        hospital.admit_patient(patient, announce=False)

    print("\n20 sample patients loaded successfully.") 
                
        

# ==================================================
# START PROGRAM
# ==================================================

if __name__ == "__main__":

    main()