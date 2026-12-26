"""Bureau code -> label tables.

The JSON carries some fields as raw CIBIL codes. A code that is not listed
here is printed as it was received, never guessed at.
"""

ADDRESS_CATEGORY = {
    "01": "Permanent Address",
    "02": "Residence Address",
    "03": "Office Address",
    "04": "Not Categorized",
    "05": "Mortgage Property Address",
}

RESIDENCE_CODE = {"01": "Owned", "02": "Rented"}

TELEPHONE_TYPE = {
    "00": "Not Classified",
    "01": "Mobile Phone",
    "02": "Home Phone",
    "03": "Office Phone",
}

PAYMENT_FREQUENCY = {"01": "Weekly", "02": "Fortnightly", "03": "Monthly", "04": "Quarterly"}

ID_TYPE = {
    "TaxId": "Income Tax ID Number (PAN)",
    "PassportId": "Passport Number",
    "VoterId": "Voter ID Number",
    "DriversLicenseId": "Driver's License Number",
    "DriverLicenseId": "Driver's License Number",
    "RationCardId": "Ration Card Number",
    "SocialId": "Social ID",
    "CkycId": "CKYC ID",
}

STATE = {
    "01": "JK", "02": "HP", "03": "PB", "04": "CH", "05": "UK", "06": "HR",
    "07": "DL", "08": "RJ", "09": "UP", "10": "BR", "11": "SK", "12": "AR",
    "13": "NL", "14": "MN", "15": "MZ", "16": "TR", "17": "ML", "18": "AS",
    "19": "WB", "20": "JH", "21": "OR", "22": "CG", "23": "MP", "24": "GJ",
    "25": "DD", "26": "DN", "27": "MH", "28": "AP", "29": "KA", "30": "GA",
    "31": "LD", "32": "KL", "33": "TN", "34": "PY", "35": "AN", "36": "TS",
    "99": "APO",
}

# Shared by enquiry purpose and (when sent as a code) account type.
LOAN_TYPE = {
    "00": "Other",
    "01": "Auto Loan (Personal)",
    "02": "Housing Loan",
    "03": "Property Loan",
    "04": "Loan Against Shares/Securities",
    "05": "Personal Loan",
    "06": "Consumer Loan",
    "07": "Gold Loan",
    "08": "Education Loan",
    "09": "Loan to Professional",
    "10": "Credit Card",
    "11": "Leasing",
    "12": "Overdraft",
    "13": "Two-Wheeler Loan",
    "14": "Non-Funded Credit Facility",
    "15": "Loan Against Bank Deposits",
    "16": "Fleet Card",
    "17": "Commercial Vehicle Loan",
    "31": "Secured Credit Card",
    "32": "Used Car Loan",
    "33": "Construction Equipment Loan",
    "34": "Tractor Loan",
    "35": "Corporate Credit Card",
    "36": "Kisan Credit Card",
    "37": "Loan on Credit Card",
    "40": "Microfinance - Business Loan",
    "41": "Microfinance - Personal Loan",
    "42": "Microfinance - Housing Loan",
    "43": "Microfinance - Other",
    "51": "Business Loan - General",
    "61": "Business Loan - Unsecured",
}
