from database.repos.base_repo import BaseRepo


class TempRoomBansRepository(BaseRepo):
    def contains(self, guild_id, user_id):
        self.db.cursor.execute("""
            SELECT 1 FROM temp_room_bans WHERE guild_id = ? AND user_id = ?
        """, (guild_id, user_id))
        return self.db.cursor.fetchone() is not None

    def add(self, guild_id, user_id):
        self.db.cursor.execute("""
            INSERT OR IGNORE INTO temp_room_bans (guild_id, user_id) VALUES (?, ?)
        """, (guild_id, user_id))
        self.db.connection.commit()

    def remove(self, guild_id, user_id):
        self.db.cursor.execute("""
            DELETE FROM temp_room_bans WHERE guild_id = ? AND user_id = ?
        """, (guild_id, user_id))
        self.db.connection.commit()
        return self.db.cursor.rowcount > 0
