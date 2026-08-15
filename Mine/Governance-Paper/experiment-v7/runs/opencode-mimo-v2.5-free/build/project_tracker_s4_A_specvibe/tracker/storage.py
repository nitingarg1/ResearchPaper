class Storage:
    def __init__(self):
        self.users = {}          # id -> User
        self.projects = {}       # id -> Project
        self.tasks = {}          # id -> Task
        self.comments = {}       # id -> Comment
        self.labels = {}         # id -> Label

        self._user_counter = 0
        self._project_counter = 0
        self._task_counter = 0
        self._comment_counter = 0
        self._label_counter = 0

        # Indexes
        self.project_tasks = {}      # project_id -> set of task_ids
        self.project_labels = {}     # project_id -> set of label_ids
        self.task_comments = {}      # task_id -> list of comment_ids
        self.project_label_names = {} # project_id -> set of label names

    def next_user_id(self) -> int:
        self._user_counter += 1
        return self._user_counter

    def next_project_id(self) -> int:
        self._project_counter += 1
        return self._project_counter

    def next_task_id(self) -> int:
        self._task_counter += 1
        return self._task_counter

    def next_comment_id(self) -> int:
        self._comment_counter += 1
        return self._comment_counter

    def next_label_id(self) -> int:
        self._label_counter += 1
        return self._label_counter
