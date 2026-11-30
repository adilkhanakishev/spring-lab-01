package kz.iitu.springlab.task;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

public record UpdateTaskStatusRequest(
        boolean completed
) {
    @JsonCreator
    public UpdateTaskStatusRequest(@JsonProperty("completed") boolean completed) {
        this.completed = completed;
    }
}
