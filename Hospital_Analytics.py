import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

# Ensure reports folder exists
os.makedirs("reports", exist_ok=True)

class HospitalAnalytics:
    """
    Performs analytics on hospital data.
    """

    def __init__(self, hospital):
        self.hospital = hospital

    def create_dataframe(self):
        """
        Convert hospital patients into a pandas DataFrame.
        """

        records = []

        for patient in self.hospital.patients:
            records.append(patient.to_dict())

        df = pd.DataFrame(records)

        return df
        

            
    def export_patients_csv(self, path="reports/patients.csv"):
        """
        Export all patients to CSV using pandas.
        """

        df = self.create_dataframe()

        df.to_csv(path, index=False)

        print(f"\n✓ Patient data exported successfully to {path}")
        
    def load_patients_csv(self, path="reports/patients.csv"):
        """
        Load patient CSV into a DataFrame.
        """

        try:

            df = pd.read_csv(path)

            print("\n===== DATAFRAME INFO =====")
            print(df.info())

            print("\nShape:", df.shape)

            print("\nMissing Values")
            print(df.isnull().sum())

            return df

        except FileNotFoundError:

            print(f"\n{path} was not found.")
            return None
        
    def clean_data(self, path="reports/patients.csv"):
        """
        Clean and enrich patient data.
        """

        df = pd.read_csv(path)

        # Clean names
        df["Name"] = (
            df["Name"]
            .str.strip()
            .str.title()
        )

        # Create Current Status if it doesn't exist
        if "Current Status" not in df.columns:
            df["Current Status"] = "admitted"

        df["Current Status"] = (
            df["Current Status"]
            .str.lower()
        )

        # Convert age
        df["Age"] = pd.to_numeric(
            df["Age"],
            errors="coerce"
        )

        df["Age"] = df["Age"].fillna(
            df["Age"].median()
        )

        # Age group
        def age_group(age):

            if age < 18:
                return "Paediatric"

            elif age < 60:
                return "Adult"

            return "Senior"

        df["Age Group"] = df["Age"].apply(age_group)

        # Priority label
        def priority(level):

            if level >= 4:
                return "Critical"

            elif level >= 2:
                return "Moderate"

            return "Routine"

        df["Priority Label"] = (
            df["Urgency"]
            .apply(priority)
        )

        df.to_csv(path, index=False)

        print("\n✓ Data cleaned successfully.")

        return df

    # Add the new method HERE
    def diagnosis_chart(self):
        """
        Question: What are the most common diagnoses among patients?
        """

        # Create DataFrame
        df = self.create_dataframe()
    

        # Count diagnoses
        if not df.empty:
            diagnosis_counts = df["Diagnosis"].value_counts()
        else:
            diagnosis_counts = pd.Series(dtype=int)
        
        # Create chart
        plt.figure(figsize=(10, 6))

        if not diagnosis_counts.empty:
            diagnosis_counts.plot(kind="bar")

        plt.title("Patients by Diagnosis")

        plt.xlabel("Diagnosis")

        plt.ylabel("Number of Patients")

        plt.xticks(rotation=45)

        plt.tight_layout()
        plt.savefig("reports/diagnosis_chart.png")
        plt.close()
    
    def ward_chart(self):
        """
        Question: How are patients distributed across hospital wards?
        """ 

        # Create DataFrame
        df = self.create_dataframe()

        # Count patients by ward
        if not df.empty and "Ward" in df.columns:
            ward_counts = df["Ward"].value_counts()
        else:
            ward_counts = pd.Series(dtype=int)

        # Create chart
        plt.figure(figsize=(8, 5))

        if not ward_counts.empty:
            ward_counts.plot(kind="bar")

        plt.title("Patients by Ward")

        plt.xlabel("Ward")

        plt.ylabel("Number of Patients")

        plt.xticks(rotation=0)

        plt.tight_layout()
        plt.savefig("reports/ward_chart.png")
        plt.close()
        
    def patient_type_chart(self):
        """
        Question: What proportion of patients are Emergency vs Normal?
        """

        # Create DataFrame
        df = self.create_dataframe()

        # Count patient types
        if not df.empty and "Patient Type" in df.columns:
            patient_counts = df["Patient Type"].value_counts()
        else:
            patient_counts = pd.Series(dtype=int)

        # Create figure
        plt.figure(figsize=(7, 7))

        # Draw pie chart
        if not patient_counts.empty and patient_counts.sum() > 0:
            patient_counts.plot(
                kind="pie",
                autopct="%1.1f%%",
                startangle=90
            )

        plt.title("Emergency vs Normal Patients")

        # Remove automatic y-axis label
        plt.ylabel("")

        plt.tight_layout()
        plt.savefig("reports/patient_type_chart.png")
        plt.close()
        
    def age_distribution(self):
        """
        Question: What is the age distribution of patients?
        """

        # Create DataFrame
        df = self.create_dataframe()

        # Create figure
        plt.figure(figsize=(9, 5))

        # Plot histogram
        if not df.empty and "Age" in df.columns:
            plt.hist(
                df["Age"],
                bins=10,
                edgecolor="black"
            )

        plt.title("Patient Age Distribution")

        plt.xlabel("Age")

        plt.ylabel("Number of Patients")

        plt.tight_layout()
        plt.savefig("reports/age_distribution.png")
        plt.close()
        
    def bed_occupancy_chart(self):
        """
        Question: How many hospital beds are occupied vs available?
        """

        # Count occupied beds
        occupied = sum(
            1 for bed in self.hospital.beds
            if bed.occupied
        )

        # Count available beds
        available = len(self.hospital.beds) - occupied

        # Create chart
        plt.figure(figsize=(6, 5))

        plt.bar(
            ["Occupied", "Available"],
            [occupied, available]
        )

        plt.title("Hospital Bed Occupancy")

        plt.ylabel("Number of Beds")

        plt.tight_layout()
        plt.savefig("reports/bed_occupancy.png")
        plt.close()
        
    def summary_statistics(self):
        """
        Display key hospital summary metrics.
        """

        df = self.create_dataframe()

        if df.empty:
            return {
                "Total Patients": 0,
                "Emergency Patients": 0,
                "Normal Patients": 0,
                "Average Age": 0,
                "Youngest Patient": 0,
                "Oldest Patient": 0,
                "Total Beds": len(self.hospital.beds),
                "Occupied Beds": sum(1 for bed in self.hospital.beds if bed.occupied),
                "Available Beds": len(self.hospital.beds) - sum(1 for bed in self.hospital.beds if bed.occupied),
                "Occupancy Rate": 0,
                "Most Common Diagnosis": "N/A"
            }

        total_patients = len(df)

        emergency_count = len(df[df["Patient Type"] == "Emergency"])
        normal_count = len(df[df["Patient Type"] == "Normal"])

        average_age = df["Age"].mean()
        youngest = int(df["Age"].min()) if not pd.isna(df["Age"].min()) else 0
        oldest = int(df["Age"].max()) if not pd.isna(df["Age"].max()) else 0

        occupied_beds = sum(1 for bed in self.hospital.beds if bed.occupied)
        total_beds = len(self.hospital.beds)
        available_beds = total_beds - occupied_beds

        occupancy_rate = (occupied_beds / total_beds) * 100 if total_beds > 0 else 0

        most_common_diagnosis = df["Diagnosis"].mode()[0] if not df["Diagnosis"].empty else "N/A"

        return {
            "Total Patients": total_patients,
            "Emergency Patients": emergency_count,
            "Normal Patients": normal_count,
            "Average Age": f"{average_age:.1f}",
            "Youngest Patient": youngest,
            "Oldest Patient": oldest,
            "Total Beds": total_beds,
            "Occupied Beds": occupied_beds,
            "Available Beds": available_beds,
            "Occupancy Rate": f"{occupancy_rate:.1f}",
            "Most Common Diagnosis": most_common_diagnosis
        }
