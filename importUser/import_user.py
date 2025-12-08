
import pandas as pd
import mysql.connector
from mysql.connector import Error
import configparser
import sys
import os

###############################################################################################################
# name: import_user.py
# description: load a formatted excel (xls) into a panda dataframe - remove unused columns and insert into
# a MySql employee table
# 
# imports:
# pip3 install pandas
# pip3 install openpyxl
# pip3 install xlrd
# pip3 install mysql-connector-python
#
###############################################################################################################

###############################################################################################################
# Initialize vars
###############################################################################################################
# Collect error messages:
error_messages = []


###############################################################################################################
# Verify the Excel exists
###############################################################################################################

# Specify the path to your Excel file
# excel_file_path = 'Data/MOCK_USER_DATA.xls' 

# Specify the name of the worksheet you want to read
# worksheet_name = 'MOCK_USER_DATA' 

###############################################################################################################
# read_column_names
# Create a table insert Script sql and pass back
###############################################################################################################
def read_column_names(file_path):
    df = pd.read_csv(file_path, nrows=0, keep_default_na=False)
    cols = [colname.strip() for colname in list(df.columns.values)]
    return cols


###############################################################################################################
# build_sql_insert
# Create a table insert Script sql and pass back
###############################################################################################################
def build_sql_insert(table_name, columns):
    columns_str = ', '.join(columns)
    placeholders = ', '.join(['%s'] * len(columns))
    sql = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"
    return sql    


###############################################################################################################
# import_user_upload
# takes in full excel file with path and excel file name
###############################################################################################################
def import_user_upload(excel_file_path):
    temp_csv_folder = "/Users/scottp/Documents/development/PythonProjects/importUser/Data/"
    sheet_names=""
    table_name = 'Employee_stage'

    # identify the excel worksheets
    try:
        excel_file = pd.ExcelFile(excel_file_path)
        sheet_names = excel_file.sheet_names
        print(f"Available sheets in '{excel_file_path}': {sheet_names}")
    except FileNotFoundError:
        error_messages.append(f"Error: The file '{excel_file_path}' was not found. Please verify the file path.")
        sys.exit()

    # initialize the data frame
    df = pd.DataFrame()

    #############################################################################################################
    # Read in the Excel and remove unused columns
    #############################################################################################################
    try:
        # df = pd.read_excel(excel_file_path, sheet_name=worksheet_name, parse_dates=['date_of_birth','hire_date'])#, index_col=[0])
        df = pd.read_excel(excel_file_path, sheet_name=0, parse_dates=['date_of_birth','hire_date'])#, index_col=[0])

        print("DataFrame loaded successfully:")
        # print(df.head()) # get the first 5 rows
        # print(df.describe()) # id the number of records
        # print(df.info()) # display the excel column names and data types

        # drop the date of birth and salary columns -> axis 1 indcates column
        df = df.drop(['date_of_birth','salary'],axis=1)
        # df = df.drop(['salary'],axis=1)
        # print(df.info()) # display the excel column names and data types
        # print(df.head()) # verify removed columns

    except ValueError as e:
        error_messages.append(f"Error: {e}")
        error_messages.append(f"Please check if the sheet '{sheet_names}' exists and is spelled correctly in '{excel_file_path}'.")
        # sys.exit()
    except FileNotFoundError:
        error_messages.append(f"Error: The file '{excel_file_path}' was not found. Please verify the file path.")
        # sys.exit()

    #############################################################################################################
    # Verify the contents of the excel
    #############################################################################################################
    if not df.empty:
        # Strip whitespace from column names
        df.columns = df.columns.str.strip()

        # Define the expected columns and data types	
        expected_columns = {
            'employee_id': 'object',  
            'first_name': 'object',  
            'last_name': 'object',  
            'gender': 'object',  
            'job_title': 'object',  
            'department': 'object',  
            'hire_date': 'datetime64[ns]', 
            'email': 'object',  
            'telephone': 'object'
            }
        
        # Check if required columns are present
        required_columns = ['employee_id', 'first_name', 'last_name', 'gender', 'job_title', 'department', 'hire_date', 'email', 'telephone']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            error_messages.append(f'Error: Missing required columns: {missing_columns}')

        # Check for invalid column names, and exit if they are present
        invalid_columns = [col for col in df.columns if col not in expected_columns]
        if invalid_columns:
            error_messages.append('Error: Invalid column names. Please use the provided template.')
            # sys.exit()

        # if df['email'].nunique() > 1:
        #     error_messages.append("Error: Duplicate Email IDs")

        # *** MAKE SURE UNITS A NUMBER  
        if 'employee_id' in df.columns:
            # Strip whitespace and ensure the column is numeric
            df['employee_id'] = df['employee_id'].astype(str).str.strip()
            df['employee_id'] = pd.to_numeric(df['employee_id'], errors='coerce')

        # *** CONFIRM FORMATTING OF DATE COLUMN
        try:
            df['hire_date'] = pd.to_datetime(df['hire_date'], format='%Y-%m-%d', errors='raise')
        except ValueError:
            error_messages.append("Error: 'hire_date' is not in the correct format (yyyy-mm-dd)")
        except Exception as e:
            error_messages.append(f"Error: {str(e)}")

        # Append the created by column with the default user
        df['created_by'] = 'scott'   

        # Define the mapping dictionary, which is current_mapping : maria_mapping
        column_mapping = {
            'employee_id': 'employee_id',  
            'first_name': 'first_name',  
            'last_name': 'last_name',  
            'gender': 'gender',  
            'job_title': 'title',  
            'department': 'division_name',  
            'hire_date': 'hire_date', 
            'email': 'email_id',  
            'telephone': 'telephone',
            'created_by': 'created_by'
            }
        
        # Rename the columns in df
        df_maria = df.rename(columns=column_mapping)

        # Define the desired column order
        maria_cols = [
            'employee_id',  
            'first_name',  
            'last_name',  
            'gender',  
            'title',  
            'division_name',  
            'hire_date', 
            'email_id',  
            'telephone',
            'created_by'
        ]

        # Filter maria_cols to include only those columns that exist in df
        existing_cols = [col for col in maria_cols if col in df_maria.columns]

        # Reorder the columns in df and drop columns that are entirely null
        df_maria = df_maria[existing_cols].dropna(axis=1, how='all')        

        # *** UPLOAD TO MARIA: 
        # Ensure the script is running in the correct directory
        os.chdir(os.path.dirname(os.path.abspath(__file__)))

        # Define the relative path to the CSV file
        csv_dir = 'Temp'
        csv_path = os.path.join(csv_dir, 'temp_user_import.csv')

        # Ensure the directory exists
        if not os.path.exists(csv_dir):
            os.makedirs(csv_dir)

        # Save df_maria as a CSV file
        try:
            df_maria.to_csv(csv_path, index=False)
        except Exception as e:
            error_messages.append(f"An error occurred while saving the file: {e}")


    #############################################################################################################
    #  CHECK FOR ERRORS... IF THERE ARE ERRORS, RETURN ERROR, OTHERWISE CONTINUE
    #############################################################################################################
    if error_messages:
        print(error_messages)
        sys.exit()


    if not df.empty:

        # Create a ConfigParser object
        config = configparser.ConfigParser()

        # Read the configuration file
        config.read('env.ini')

        # Get connection details from the 'mysql' section
        db_host = config['mysql']['host']
        db_port = config['mysql']['port']
        db_user = config['mysql']['user']
        db_password = config['mysql']['password']
        db_name = config['mysql']['database']

        try:
            # Connect to MySQL
            cnx = mysql.connector.connect(
                host=db_host,
                # port=db_port,
                user=db_user,
                password=db_password,
                database=db_name
            )
            print("Successfully connected to MySQL!")

            # Create a cursor and Clear out the staging table
            cur_maria=cnx.cursor()
            cur_maria.execute(f"DELETE FROM {table_name} WHERE 1 = 1")
            cnx.commit()
            print("Successfully cleared Employee_stage")

            # Data columns (total 9 columns):
            #  #   Column       Non-Null Count  Dtype         
            # ---  ------       --------------  -----         
            #  0   employee_id  1000 non-null   int64         
            #  1   first_name   1000 non-null   object        
            #  2   last_name    1000 non-null   object        
            #  3   gender       1000 non-null   object        
            #  4   job_title    1000 non-null   object        
            #  5   department   1000 non-null   object        
            #  6   hire_date    1000 non-null   datetime64[ns]
            #  7   email        1000 non-null   object        
            #  8   telephone    1000 non-null   object

            # Read column names from the CSV file
            columns = read_column_names(csv_path)

            # Construct the SQL INSERT statement
            insert_sql = build_sql_insert(table_name, columns)

            # Read the data from the CSV file
            df_upload = pd.read_csv(csv_path)

            # Insert data into the database using executemany for better performance
            data_to_insert = [tuple(row) for row in df_upload.itertuples(index=False, name=None)]
            cur_maria.executemany(insert_sql, data_to_insert)

            # Commit the transaction
            cnx.commit()

            # Delete the CSV file after successful upload
            os.remove(csv_path)

            # Call the stored proc that inserts new Divisions and user records OR updates updates existing
            cur_maria.execute(f"CALL upd_user_info('scott')")
            cnx.commit()
            
            # close the maria connection           
            cnx.close() 

            #for test - get top 5 recs
            # top_5_df = df.head(5)

            # separator=" VALUES "
            # insertquery="INSERT INTO Employee_stage (employee_id,first_name,last_name,telephone,email_id,title,gender,hire_date,division_name,created_by) "
            # # insertquery=""

            # for(row,rs) in top_5_df.iterrows():
            #     employee_id=str(int(rs["employee_id"]))
            #     first_name=str(rs["first_name"])
            #     last_name=str(rs["last_name"])
            #     gender=str(rs["gender"])
            #     job_title=str(rs["job_title"])
            #     department=str(rs["department"])
            #     hire_date=str(rs["hire_date"])
            #     email=str(rs["email"])
            #     telephone=str(rs["telephone"])

            #     insertquery=insertquery+separator+"("+employee_id+",'"+first_name+"','"+last_name+"','"+telephone+"','"+email+"','"+job_title+"','"+gender+"','"+hire_date+"','"+department+"','scott')"
            #     # query=query+separator+"("+employee_id+",'"+first_name+"')"
            #     separator=" , "
                
            # # print(insertquery)
            # cur.execute(insertquery)
            # cnx.commit()

            # cnx.close()
        except mysql.connector.Error as err:
            print(f"Error connecting to MySQL: {err}")
        
    else:
        print("error reading dataframe")

if __name__ == "__main__":
   import_user_upload(r"/Users/scottp/Documents/development/PythonProjects/importUser/Data/MOCK_USER_DATA.xls")

