from database.DB_connect import DBConnect
from model.magazzino import Magazzino
class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_rotte(year):
        conn = DBConnect.get_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id, nome, citta, superficie,
                   capienza, attivo
            FROM magazzino
        """

        cursor.execute(query)

        id_map = {}

        for row in cursor:
            magazzino = Magazzino(**row)
            id_map[magazzino.id] = magazzino

        query = """
            SELECT id_magazzino1, id_magazzino2,
                   distanza, tipo_strada
            FROM rotta
            WHERE anno <= %s
        """

        cursor.execute(query, (year,))

        result = []

        for row in cursor:
            m1 = id_map[row["id_magazzino1"]]
            m2 = id_map[row["id_magazzino2"]]
            distanza = float(row["distanza"])
            tipo = row["tipo_strada"]

            result.append((m1, m2, distanza, tipo))

        cursor.close()
        conn.close()

        return result
