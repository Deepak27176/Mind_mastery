
from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider

from db_creds import * 
# Connect to the Cassandra cluster
auth_provider = PlainTextAuthProvider(username=CASSANDRA_USERNAME, password=CASSANDRA_PASSWORD)  # Replace with your credentials
cluster = Cluster(CASSANDRA_HOSTS, auth_provider=auth_provider)  # Replace with your Cassandra node's IP
session = cluster.connect()

# Create Keyspace
KEYSPACE = CASSANDRA_KEYSPACE


# Use the keyspace
session.set_keyspace(KEYSPACE)

alterations = [
# f"""
#     ALTER TABLE deck ALTER time TYPE TIMESTAMP;
# """,
# f"""
#     ALTER TABLE flashcard ALTER time TYPE TIMESTAMP;
# """,
# f"""
#     ALTER TABLE mcq ALTER time TYPE TIMESTAMP;
# """,
# f"""
#     ALTER TABLE qna ALTER time TYPE TIMESTAMP;
# """,
# f"""
#     ALTER TABLE concept ALTER time TYPE TIMESTAMP;
# """,
# f"""
#     ALTER TABLE progress ALTER time TYPE TIMESTAMP;
# """,
# """
#     DROP TABLE deck;
# """,
# f"""
#     DROP TABLE referral;
# """
]

for alter in alterations:
    try:
        session.execute(alter)
    except Exception as e:
        print(alter, e)



