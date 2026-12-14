from database.DB_connect import DBConnect

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_all_magazzini():
        """
        Recupera tutti i magazzini dalla tabella 'magazzino'.
        :return: dizionario {id_magazzino: oggetto Magazzino}
        """
        from model.magazzino import Magazzino

        cnx = DBConnect.get_connection()
        result = {}
        if cnx is None:
            print("Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True, buffered=True)
        query = """ SELECT * FROM magazzino """
        try:
            cursor.execute(query)
            for row in cursor:
                magazzino = Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=row["superficie"],
                    capienza=row["capienza"],
                    attivo=bool(row["attivo"])
                )
                result[magazzino.id] = magazzino
        except Exception as e:
            print(f"Errore durante la query get_all_magazzini: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result

    @staticmethod
    def get_rotte_fino_ad_anno(anno_max: int):
        """
        Recupera tutte le rotte aperte fino all'anno selezionato (anno <= anno_max).
        :param anno_max: anno limite selezionato dall'utente (es. 2000)
        :return: lista di tuple (id_magazzino1, id_magazzino2, distanza, tipo_strada)
        """
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True, buffered=True)
        query = """
                SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada
                FROM rotta
                WHERE anno <= %s
            """
        try:
            cursor.execute(query, (anno_max,))
            for row in cursor:
                result.append((
                    row["id_magazzino1"],
                    row["id_magazzino2"],
                    float(row["distanza"]),
                    row["tipo_strada"]
                ))
        except Exception as e:
            print(f"Errore durante la query get_rotte_fino_ad_anno: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result
