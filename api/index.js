import {PostgresRepository} from '../src/repository.mjs';import {createHandler} from '../src/http.mjs';
export default createHandler(new PostgresRepository());
