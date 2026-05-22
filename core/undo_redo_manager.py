class UndoRedoManager:
    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []

    def push_state(self, state):
        self.undo_stack.append(state)
        self.redo_stack.clear()
        if len(self.undo_stack) > 50: # Limit history
            self.undo_stack.pop(0)

    def undo(self, current_state):
        if not self.undo_stack:
            return None
        self.redo_stack.append(current_state)
        return self.undo_stack.pop()

    def redo(self, current_state):
        if not self.redo_stack:
            return None
        self.undo_stack.append(current_state)
        return self.redo_stack.pop()
