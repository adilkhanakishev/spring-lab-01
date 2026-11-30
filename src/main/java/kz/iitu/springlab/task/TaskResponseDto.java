package kz.iitu.springlab.task;

import java.time.LocalDateTime;

public record TaskResponseDto(
        Long id,
        String title,
        boolean completed,
        LocalDateTime createdAt
) {
    public static TaskResponseDto fromEntity(Task task) {
        return new TaskResponseDto(
                task.getId(),
                task.getTitle(),
                task.isCompleted(),
                task.getCreatedAt()
        );
    }
}
