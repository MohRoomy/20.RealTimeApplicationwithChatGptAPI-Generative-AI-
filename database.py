import pyodbc

SERVER = r"ROOMY-PC\SQLEXPRESS"
DATABASE = "TourismAI"

def get_connection():
    return pyodbc.connect(
        f"""
        DRIVER={{ODBC Driver 17 for SQL Server}};
        SERVER={SERVER};
        DATABASE={DATABASE};
        Trusted_Connection=yes;
        """
    )

def init_db():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    IF NOT EXISTS (
        SELECT * FROM sys.tables WHERE name='Customers'
    )
    CREATE TABLE Customers
    (
        id INT IDENTITY(1,1) PRIMARY KEY,
        name NVARCHAR(200),
        email NVARCHAR(200),
        phone NVARCHAR(50),
        created_at DATETIME DEFAULT GETDATE()
    )
    """)

    cur.execute("""
    IF NOT EXISTS (
        SELECT * FROM sys.tables WHERE name='ChatHistory'
    )
    CREATE TABLE ChatHistory
    (
        id INT IDENTITY(1,1) PRIMARY KEY,
        customer_id INT,
        question NVARCHAR(MAX),
        answer NVARCHAR(MAX),
        created_at DATETIME DEFAULT GETDATE()
    )
    """)

    conn.commit()
    conn.close()

def save_customer(name, email, phone):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO Customers(name,email,phone)
    OUTPUT INSERTED.id
    VALUES(?,?,?)
    """, name, email, phone)

    customer_id = cur.fetchone()[0]

    conn.commit()
    conn.close()

    return customer_id

def save_chat(customer_id, question, answer):

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO ChatHistory
    (
        customer_id,
        question,
        answer
    )
    VALUES(?,?,?)
    """, customer_id, question, answer)

    conn.commit()
    conn.close()