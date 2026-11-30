package kz.iitu.springlab.task;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record CreateTaskRequest(
        @NotBlank(message = "Title must not be blank")
        @Size(max = 255, message = "Title must not exceed 255 characters")
        String title,
        Boolean completed
) {
    public CreateTaskRequest(String title) {
        this(title, false);
    }

    public boolean isCompletedOrDefault() {
        return completed != null && completed;
    }
}
